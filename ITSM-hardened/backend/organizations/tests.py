from rest_framework.test import APITestCase
from authentication.models import CustomUser
from assets.models import Actif
from organizations.models import Direction
from organizations.serializers import DirectionSerializer
from organizations.views import DirectionViewSet
from django.db import IntegrityError, transaction, connection, close_old_connections
from django.test import TransactionTestCase
from unittest import skipUnless
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier


class DirectionTests(APITestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create_user('admin@example.test', role='super_admin')
        self.direction = Direction.objects.create(nom='Direction RH')
        self.client.force_authenticate(self.admin)
        self.url = f'/api/v1/directions/{self.direction.pk}/'

    def test_crud_and_normalization(self):
        response = self.client.post('/api/v1/directions/', {'nom': '  Direction   IT ', 'responsable': ' A   B '})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['nom'], 'Direction IT')
        self.assertEqual(response.data['responsable'], 'A B')
        url = f"/api/v1/directions/{response.data['id']}/"
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get('/api/v1/directions/').status_code, 200)
        self.assertEqual(self.client.patch(url, {'nom': 'Direction Finance'}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_invalid_and_duplicate_names(self):
        for nom in ['', '   ', 'x' * 151, 'direction rh', 'Direction   RH']:
            with self.subTest(nom=nom):
                self.assertEqual(self.client.post('/api/v1/directions/', {'nom': nom}).status_code, 400)
        other = Direction.objects.create(nom='Autre')
        self.assertEqual(self.client.patch(f'/api/v1/directions/{other.pk}/', {'nom': 'direction rh'}).status_code, 400)
        self.assertEqual(self.client.patch(self.url, {'nom': 'Direction RH'}).status_code, 200)
        Direction.objects.create(nom='Direction Générale')
        self.assertEqual(self.client.post('/api/v1/directions/', {'nom': 'DIRECTION GÉNÉRALE'}).status_code, 400)
        self.assertEqual(self.client.post('/api/v1/directions/', {'nom': 'Direction Generale'}).status_code, 400)

    def test_database_constraint_rejects_duplicate_after_preflight_validation(self):
        first = DirectionSerializer(data={'nom': 'Direction Générale'})
        second = DirectionSerializer(data={'nom': 'DIRECTION GENERALE'})
        self.assertTrue(first.is_valid(), first.errors)
        self.assertTrue(second.is_valid(), second.errors)
        first.save()
        from rest_framework.exceptions import ValidationError
        with self.assertRaises(ValidationError) as caught:
            DirectionViewSet().perform_create(second)
        self.assertIn('déjà', str(caught.exception.detail))
        self.assertEqual(Direction.objects.filter(nom_normalise='direction generale').count(), 1)

    def test_model_save_and_rename_keep_the_database_key_in_sync(self):
        direction = Direction.objects.create(nom='Générale')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Direction.objects.create(nom='GENERALE')
        direction.nom = 'Financière'
        direction.save(update_fields=['nom'])
        direction.refresh_from_db()
        self.assertEqual(direction.nom_normalise, 'financiere')
        self.assertEqual(Direction.objects.create(nom='Generale').nom_normalise, 'generale')

    def test_competing_update_returns_a_validation_response(self):
        Direction.objects.create(nom='Générale')
        with patch.object(DirectionSerializer, 'validate_nom', return_value='GENERALE'):
            response = self.client.patch(self.url, {'nom': 'GENERALE'})
        self.assertEqual(response.status_code, 400)
        self.assertIn('déjà', str(response.data))
        self.direction.refresh_from_db()
        self.assertEqual(self.direction.nom, 'Direction RH')

    def test_bulk_writes_cannot_bypass_normalization(self):
        with self.assertRaises(ValueError):
            Direction.objects.filter(pk=self.direction.pk).update(nom='Générale')
        Direction.objects.bulk_create([Direction(nom='Générale')])
        with self.assertRaises(IntegrityError), transaction.atomic():
            Direction.objects.bulk_create([Direction(nom='GENERALE')])

    def test_write_rbac_and_existing_read_access(self):
        for role in ['it_admin', 'it_operator', 'service_manager', 'auditor', 'employee']:
            user = CustomUser.objects.create_user(f'{role}@example.test', role=role)
            self.client.force_authenticate(user)
            with self.subTest(role=role):
                self.assertEqual(self.client.get(self.url).status_code, 200)
                self.assertEqual(self.client.get('/api/v1/directions/').status_code, 200)
                self.assertEqual(self.client.post('/api/v1/directions/', {'nom': 'New'}).status_code, 403)
                self.assertEqual(self.client.patch(self.url, {'nom': 'New'}).status_code, 403)
                self.assertEqual(self.client.put(self.url, {'nom': 'New'}).status_code, 403)
                self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.client.force_authenticate(None)
        self.assertIn(self.client.get(self.url).status_code, [401, 403])
        self.assertIn(self.client.post('/api/v1/directions/', {'nom': 'New'}).status_code, [401, 403])

    def test_user_reference_prevents_deletion(self):
        self.admin.direction = self.direction
        self.admin.save(update_fields=['direction'])
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 400)
        self.assertIn('rattachés', str(response.data))
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.direction_id, self.direction.pk)
        self.assertTrue(Direction.objects.filter(pk=self.direction.pk).exists())

    def test_asset_reference_prevents_deletion(self):
        asset = Actif.objects.create(direction=self.direction, type='PC', marque='Dell', modele='Test',
                                     numero_serie='SN1', numero_inventaire='INV1',
                                     date_achat='2025-01-01', fin_garantie='2027-01-01')
        self.assertEqual(self.client.delete(self.url).status_code, 400)
        asset.refresh_from_db()
        self.assertEqual(asset.direction_id, self.direction.pk)


@skipUnless(connection.vendor == 'postgresql', 'Concurrent writers require PostgreSQL; SQLite shared test connections lock tables.')
class ConcurrentDirectionTests(TransactionTestCase):
    def test_concurrent_normalized_inserts_have_one_winner(self):
        barrier = Barrier(2)

        def create(name):
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                with transaction.atomic():
                    Direction.objects.create(nom=name)
                return 'created'
            except IntegrityError:
                return 'duplicate'
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(create, ['Direction Générale', 'DIRECTION GENERALE']))
        self.assertCountEqual(results, ['created', 'duplicate'])
        self.assertEqual(Direction.objects.count(), 1)

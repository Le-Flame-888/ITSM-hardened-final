from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class NormalizedDirectionMigrationTests(TransactionTestCase):
    old = [('organizations', '0001_initial')]
    new = [('organizations', '0002_direction_normalized_name')]

    def setUp(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.old)
        self.Direction = executor.loader.project_state(self.old).apps.get_model('organizations', 'Direction')

    def tearDown(self):
        # Restore the schema for subsequent tests, including a deliberately failed migration.
        self.Direction.objects.all().delete()
        MigrationExecutor(connection).migrate(self.new)
        super().tearDown()

    def test_backfills_without_changing_names(self):
        direction = self.Direction.objects.create(nom='  Direction Générale  ')
        executor = MigrationExecutor(connection)
        executor.migrate(self.new)
        model = executor.loader.project_state(self.new).apps.get_model('organizations', 'Direction')
        updated = model.objects.get(pk=direction.pk)
        self.assertEqual(updated.nom, '  Direction Générale  ')
        self.assertEqual(updated.nom_normalise, 'direction generale')

    def test_stops_and_preserves_conflicting_records(self):
        first = self.Direction.objects.create(nom='Générale')
        second = self.Direction.objects.create(nom='GENERALE')
        with self.assertRaisesRegex(RuntimeError, 'Migration interrompue'):
            MigrationExecutor(connection).migrate(self.new)
        self.assertEqual(self.Direction.objects.count(), 2)
        self.assertEqual(self.Direction.objects.get(pk=first.pk).nom, 'Générale')
        self.assertEqual(self.Direction.objects.get(pk=second.pk).nom, 'GENERALE')

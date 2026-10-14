import uuid
from django.db import models
from organizations.normalization import normalize_direction_name


class DirectionQuerySet(models.QuerySet):
    def update(self, **kwargs):
        if 'nom' in kwargs or 'nom_normalise' in kwargs:
            raise ValueError('Use Direction.save() to keep normalized names consistent.')
        return super().update(**kwargs)

    def bulk_create(self, objs, **kwargs):
        objs = list(objs)
        for obj in objs:
            obj.nom_normalise = normalize_direction_name(obj.nom)
        if kwargs.get('update_conflicts'):
            raise ValueError('Use Direction.save() for name updates.')
        return super().bulk_create(objs, **kwargs)

class Direction(models.Model):
    objects = DirectionQuerySet.as_manager()
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=150, unique=True, verbose_name="Nom de la direction")
    nom_normalise = models.CharField(max_length=600, unique=True, editable=False)
    responsable = models.CharField(max_length=150, blank=True, null=True, verbose_name="Responsable")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        update_fields = kwargs.get('update_fields')
        if update_fields is None or 'nom' in update_fields:
            self.nom_normalise = normalize_direction_name(self.nom)
            if update_fields is not None:
                kwargs['update_fields'] = set(update_fields) | {'nom_normalise'}
        elif 'nom_normalise' in update_fields:
            raise ValueError('Normalized names cannot be updated independently.')
        return super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Direction"
        verbose_name_plural = "Directions"
        ordering = ['nom']
        constraints = [
            models.CheckConstraint(condition=~models.Q(nom_normalise=''), name='direction_normalized_name_nonempty'),
        ]

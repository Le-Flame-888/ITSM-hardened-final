import unicodedata
from django.db import migrations, models


def backfill_names(apps, schema_editor):
    Direction = apps.get_model('organizations', 'Direction')
    alias = schema_editor.connection.alias
    groups = {}
    rows = []
    for direction in Direction.objects.using(alias).all():
        decomposed = unicodedata.normalize('NFKD', unicodedata.normalize('NFKC', direction.nom).casefold())
        key = ' '.join(''.join(char for char in decomposed if not unicodedata.combining(char)).split())
        groups.setdefault(key, []).append(f'{direction.pk}: {direction.nom}')
        rows.append((direction.pk, key))
    conflicts = [names for key, names in groups.items() if not key or len(names) > 1]
    if conflicts:
        raise RuntimeError('Migration interrompue : noms de directions vides ou dupliqués après normalisation. '
                           'Résoudre explicitement les dossiers concernés, sans suppression automatique : ' + repr(conflicts))
    for pk, key in rows:
        Direction.objects.using(alias).filter(pk=pk).update(nom_normalise=key)


class Migration(migrations.Migration):
    dependencies = [('organizations', '0001_initial')]
    operations = [
        migrations.AddField(model_name='direction', name='nom_normalise', field=models.CharField(max_length=600, null=True, editable=False)),
        migrations.RunPython(backfill_names, migrations.RunPython.noop),
        migrations.AlterField(model_name='direction', name='nom_normalise', field=models.CharField(max_length=600, unique=True, editable=False)),
        migrations.AddConstraint(model_name='direction', constraint=models.CheckConstraint(condition=~models.Q(nom_normalise=''), name='direction_normalized_name_nonempty')),
    ]

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def assign_existing_dishes(apps, schema_editor):
    Potluck = apps.get_model('pages', 'Potluck')
    Dish = apps.get_model('pages', 'Dish')
    potluck = Potluck.objects.create(
        title='Community Potluck',
        description='Friends, family and coworkers are welcome.'
    )
    Dish.objects.filter(potluck__isnull=True).update(potluck=potluck)


class Migration(migrations.Migration):
    dependencies = [
        ('pages', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Potluck',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=100)),
                ('description', models.TextField(blank=True)),
            ],
        ),
        migrations.AddField(
            model_name='dish',
            name='owner',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='dish',
            name='potluck',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name='dishes', to='pages.potluck'),
        ),
        migrations.RunPython(assign_existing_dishes, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='dish',
            name='potluck',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dishes', to='pages.potluck'),
        ),
    ]

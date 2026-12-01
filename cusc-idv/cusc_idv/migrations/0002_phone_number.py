from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('cusc_idv', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='identitysubmission',
            name='phone_number',
            field=models.CharField(blank=True, default='', max_length=15, verbose_name='Số điện thoại'),
            preserve_default=False,
        ),
    ]

from django.db import migrations, models


def to_e164(apps, schema_editor):
    """So cu dang 0912345678 (Viet Nam) -> +84912345678."""
    S = apps.get_model('cusc_idv', 'IdentitySubmission')
    for sub in S.objects.exclude(phone_number='').exclude(phone_number__startswith='+'):
        p = sub.phone_number
        sub.phone_number = '+84' + (p[1:] if p.startswith('0') else p)
        sub.save(update_fields=['phone_number'])


class Migration(migrations.Migration):

    dependencies = [
        ('cusc_idv', '0002_phone_number'),
    ]

    operations = [
        migrations.AlterField(
            model_name='identitysubmission',
            name='phone_number',
            field=models.CharField(blank=True, max_length=16, verbose_name='Số điện thoại'),
        ),
        migrations.RunPython(to_e164, migrations.RunPython.noop),
    ]

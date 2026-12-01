import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import cusc_idv.models


class Migration(migrations.Migration):
    """0.6.0: dat ten anh theo ma so hoc vien + bang ghi nhan loi chuc mung chung chi.

    Khong doi du lieu cu: anh da luu giu nguyen ten cu (user_<id>/...).
    """

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('cusc_idv', '0003_phone_e164'),
    ]

    operations = [
        migrations.AlterField(
            model_name='identitysubmission',
            name='id_front',
            field=models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_front, verbose_name='CCCD mặt trước'),
        ),
        migrations.AlterField(
            model_name='identitysubmission',
            name='id_back',
            field=models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_back, verbose_name='CCCD mặt sau'),
        ),
        migrations.AlterField(
            model_name='identitysubmission',
            name='portrait',
            field=models.FileField(storage=cusc_idv.models.private_storage, upload_to=cusc_idv.models.upload_portrait, verbose_name='Ảnh chân dung'),
        ),
        migrations.CreateModel(
            name='CertificateCongrats',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('course_id', models.CharField(max_length=255, verbose_name='Khóa học')),
                ('emailed_at', models.DateTimeField(blank=True, null=True, verbose_name='Đã gửi email')),
                ('seen_at', models.DateTimeField(blank=True, null=True, verbose_name='Đã xem lời chúc mừng')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cusc_idv_congrats', to=settings.AUTH_USER_MODEL, verbose_name='Học viên')),
            ],
            options={
                'verbose_name': 'Lời chúc mừng chứng chỉ',
                'verbose_name_plural': 'Lời chúc mừng chứng chỉ',
                'constraints': [models.UniqueConstraint(fields=('user', 'course_id'), name='cusc_idv_congrats_user_course')],
            },
        ),
    ]

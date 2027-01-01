import os

from celery import Celery

# تنظیمات پیش‌فرض جنگو برای Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

# ساخت شیء Celery
app = Celery('core')

# خواندن تنظیمات از settings.py (با پیشوند CELERY_)
app.config_from_object('django.conf:settings', namespace='CELERY')

# پیدا کردن خودکار وظایف (tasks) در همه اپ‌ها
app.autodiscover_tasks()
# استفاده از تصویر رسمی پایتون 3.12 به عنوان پایه
FROM python:3.12-slim-bookworm

# تنظیم متغیرهای محیطی برای جلوگیری از نوشتن فایل .pyc
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# تنظیم پوشه کاری داخل کانتینر
WORKDIR /app

# بازنویسی فایل مخازن Debian با میرور ایرانی (شاتل)
RUN rm -f /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' \
    'deb http://mirror.shatel.ir/debian bookworm main' \
    'deb http://mirror.shatel.ir/debian-security bookworm-security main' \
    > /etc/apt/sources.list

# نصب پیش‌نیازهای سیستمی
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*
    
# کپی و نصب پکیج‌های پایتون
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# کپی بقیه کدهای پروژه
COPY . /app/

# دستور اجرای سرور جنگو
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
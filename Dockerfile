# ============================================
# مرحله ۱: Builder (نصب پکیج‌ها و پیش‌نیازها)
# ============================================
FROM python:3.12-slim-bookworm AS builder

# تنظیم متغیرهای محیطی
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# تعیین پوشه کاری
WORKDIR /app

# نصب پیش‌نیازهای سیستمی (با میرور ایرانی)
RUN rm -f /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' \
    'deb http://mirror.shatel.ir/debian bookworm main' \
    'deb http://mirror.shatel.ir/debian-security bookworm-security main' \
    > /etc/apt/sources.list && \
    apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# کپی و نصب پکیج‌های پایتون
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# ============================================
# مرحله ۲: Runtime (فقط کدها و پکیج‌های لازم)
# ============================================
FROM python:3.12-slim-bookworm

# تنظیم متغیرهای محیطی
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# تعیین پوشه کاری
WORKDIR /app

# کپی کردن پکیج‌های نصب‌شده از مرحله Builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# کپی کردن کدهای پروژه
COPY . .

# ساخت کاربر غیر-root
RUN useradd --create-home --uid 1000 appuser

# تغییر مالکیت پوشه /app به کاربر جدید
RUN chown -R appuser:appuser /app

# تغییر کاربر اجرایی به appuser
USER appuser

# دستور اجرای سرور
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
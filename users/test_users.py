import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import User


@pytest.mark.django_db
class TestUserAPI:
    def setup_method(self):
        """این متد قبل از هر تست اجرا می‌شود و یک کلاینت API می‌سازد."""
        self.client = APIClient()

    def test_create_user(self):
        """تست ساخت کاربر جدید از طریق API."""
        url = reverse('user-list')  # نام مسیر ساخته‌شده توسط router
        data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "StrongPass123",
            "password2": "StrongPass123"
        }
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.count() == 1
        assert User.objects.get().username == "testuser"

    def test_create_user_password_mismatch(self):
        """تست زمانی که دو رمز عبور با هم مطابقت ندارند."""
        url = reverse('user-list')
        data = {
            "username": "testuser2",
            "email": "test2@example.com",
            "password": "StrongPass123",
            "password2": "DifferentPass456"
        }
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_get_users_requires_auth(self):
        """تست اینکه لیست کاربران بدون لاگین قابل مشاهده نیست."""
        url = reverse('user-list')
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
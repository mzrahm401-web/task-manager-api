import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from .models import Team
from rest_framework.test import APITestCase

@pytest.mark.django_db
class TestTeamAPI(APITestCase):
    def setUp(self):
        """این متد قبل از هر تست اجرا می‌شود."""
        self.client = APIClient()
        
        # ۱. ساخت یک کاربر تستی
        self.user = User.objects.create_user(
            username='teamuser', 
            email='team@test.com', 
            password='TeamPass123'
        )
        
        # ۲. گرفتن توکن برای کاربر
        login_url = reverse('token_obtain_pair')
        login_data = {"username": "teamuser", "password": "TeamPass123"}
        response = self.client.post(login_url, login_data, format='json')
        self.token = response.data['access']
        
        # ۳. تنظیم هدر احراز هویت برای درخواست‌های بعدی
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
     

    def test_create_team(self):
        """تست ساخت تیم جدید با کاربر لاگین‌کرده."""
        url = reverse('team-list')
        data = {"name": "Test Team", "description": "A test team"}
        response = self.client.post(url, data, format='json')
        
        # بررسی کد وضعیت (۲۰۱ یعنی ساخته شد)
        assert response.status_code == status.HTTP_201_CREATED
        
        # بررسی تعداد تیم‌ها در دیتابیس
        assert Team.objects.count() == 1
        
        # بررسی اینکه سازنده به طور خودکار عضو تیم شده است
        team = Team.objects.get()
        assert self.user in team.members.all()

    def test_list_teams_requires_auth(self):
        """تست اینکه لیست تیم‌ها بدون لاگین قابل مشاهده نیست."""
        # یک کلاینت جدید بدون توکن میسازیم
        anonymous_client = APIClient()
        url = reverse('team-list')
        response = anonymous_client.get(url)
        
        # بررسی کد خطای ۴۰۱ (Unauthorized)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_only_sees_own_teams(self):
        """تست اینکه کاربر فقط تیم‌های خودش را می‌بیند."""
        # ساخت تیم اول با کاربر فعلی
        team1 = Team.objects.create(name="Team 1", created_by=self.user)
        team1.members.add(self.user)
        
        # ساخت یک کاربر دیگر و تیم او
        other_user = User.objects.create_user(username='other', password='OtherPass123')
        team2 = Team.objects.create(name="Team 2", created_by=other_user)
        team2.members.add(other_user)
        
        # درخواست لیست تیم‌ها با کاربر اول
        url = reverse('team-list')
        response = self.client.get(url)
        
        # باید فقط ۱ تیم (تیم خودش) را ببیند
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['name'] == "Team 1"


    def test_add_member(self):
        """تست اضافه کردن عضو به تیم (فقط سازنده)"""
        self.team=Team.objects.create(name='test team', created_by=self.user)
        self.team.members.add(self.user)

        other_user = User.objects.create_user(username='other', password='OtherPass123')
        url = reverse('team-add-member', args=[self.team.id])
        
        # با سازنده (خودش) تست میکنیم
        response = self.client.post(url, {'user_id': other_user.id}, format='json')
        assert response.status_code == 200
        assert other_user in self.team.members.all()
        
        # با کاربر غیرسازنده تست میکنیم
        login_url = reverse('token_obtain_pair')
        response = self.client.post(login_url, {"username": "other", "password": "OtherPass123"}, format='json')
        other_token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {other_token}')
        
        response = self.client.post(url, {'user_id': self.user.id}, format='json')
        assert response.status_code == 403    
        
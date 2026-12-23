import pytest
from rest_framework.test import APIClient
from django.urls import reverse
from users.models import User
from teams.models import Team
from rest_framework import status

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user(db):
    return User.objects.create_user(username='testuser', password= 'TestPass123')

@pytest.fixture
def authenticated_client(api_client ,user):
    login_url = reverse('token_obtain_pair')
    response = api_client.post(login_url, {'username':'testuser' , 'password':'TestPass123'}, format='json')
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return api_client

@pytest.fixture
def team(user):
    team = Team.objects.create(name= 'test team', created_by=user)
    team.members.add(user)
    return team










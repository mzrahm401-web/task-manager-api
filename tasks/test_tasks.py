import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from users.models import User
from teams.models import Team
from .models import Task, Comment
from rest_framework.test import APITestCase
from unittest.mock import patch

@pytest.mark.django_db
class TestTaskAPI(APITestCase):
    def setUp(self):
        #return super().setUp()
        self.client = APIClient()
        
        # ۱. ساخت کاربر و گرفتن توکن
        self.user = User.objects.create_user(username='taskuser', password='TaskPass123')
        login_url = reverse('token_obtain_pair')
        response = self.client.post(login_url, {"username": "taskuser", "password": "TaskPass123"}, format='json')
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        # ۲. ساخت یک تیم و اضافه کردن کاربر به آن
        self.team = Team.objects.create(name="Task Team", created_by=self.user)
        self.team.members.add(self.user)

    def test_create_task(self):
        """تست ساخت تسک جدید در تیمی که کاربر عضو آن است."""
        url = reverse('task-list')
        data = {
            "title": "Test Task",
            "description": "This is a test task",
            "team": self.team.id,
            "priority": "high",
            "status": "todo"
        }
        response = self.client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Task.objects.count() == 1
        task = Task.objects.get()
        # بررسی اینکه created_by به طور خودکار کاربر فعلی است
        assert task.created_by == self.user

    def test_create_task_in_other_team(self):
        """تست اینکه کاربر نمی‌تواند در تیمی که عضو آن نیست تسک بسازد."""
        # ساخت یک تیم دیگر با یک کاربر دیگر
        other_user = User.objects.create_user(username='otheruser', password='OtherPass123')
        other_team = Team.objects.create(name="Other Team", created_by=other_user)
        other_team.members.add(other_user)
        
        url = reverse('task-list')
        data = {
            "title": "Unauthorized Task",
            "team": other_team.id
        }
        response = self.client.post(url, data, format='json')
        
        # کاربر فعلی عضو تیم دیگر نیست، پس نباید بتواند تسک بسازد
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert Task.objects.count() == 0

    def test_list_tasks_requires_auth(self):
        """تست اینکه لیست تسک‌ها بدون لاگین قابل مشاهده نیست."""
        anonymous_client = APIClient()
        url = reverse('task-list')
        response = anonymous_client.get(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_only_sees_own_tasks(self):
        """تست اینکه کاربر فقط تسک‌های تیم‌های خودش را می‌بیند."""
        # تسک اول در تیم خودش
        Task.objects.create(title="My Task", team=self.team, created_by=self.user)
        
        # تسک دوم در تیم دیگر
        other_user = User.objects.create_user(username='other', password='OtherPass123')
        other_team = Team.objects.create(name="Other Team", created_by=other_user)
        other_team.members.add(other_user)
        Task.objects.create(title="Other Task", team=other_team, created_by=other_user)
        
        url = reverse('task-list')
        response = self.client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['title'] == "My Task"

    def test_days_until_deadline(self):
       """تست محاسبه‌ی روزهای باقی‌مانده تا ددلاین"""
       from django.utils import timezone
       from datetime import timedelta
    
       deadline = timezone.now() + timedelta(days=5)
       task = Task.objects.create(
       title="Test Deadline",
       team=self.team,
       created_by=self.user,
       deadline=deadline,
       )
    
       response = self.client.get(f'/api/tasks/{task.id}/')
       assert response.status_code == 200
       assert response.data['days_until_deadline'] in [4,5]


    def test_team_creator_permission(self):
        """تست اینکه فقط سازنده‌ی تیم بتواند حذف کند"""
        # کاربر دیگری میسازیم
        other_user = User.objects.create_user(username='other', password='OtherPass123')
        self.team.members.add(other_user)
        login_url = reverse('token_obtain_pair')
        response = self.client.post(login_url, {"username": "other", "password": "OtherPass123"}, format='json')
        other_token = response.data['access']
        
        #با کاربر غیرسازنده سعی میکنیم تیم را حذف کنیم
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {other_token}')
        url = reverse('team-detail', args=[self.team.id])
        response = self.client.delete(url)
        assert response.status_code ==status.HTTP_403_FORBIDDEN
        
    def test_filter_tasks_by_status(self):
        """تست فیلتر کردن تسک‌ها بر اساس وضعیت"""
        Task.objects.create(title="Todo Task", team=self.team, created_by=self.user, status='todo')
        Task.objects.create(title="Done Task", team=self.team, created_by=self.user, status='done')
        
        url = reverse('task-list')
        response = self.client.get(url, {'status': 'done'})
        assert response.status_code == 200
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['title'] == "Done Task"


    def test_pagination(self):
        """تست صفحه‌بندی"""
        for i in range(15):
            Task.objects.create(title=f"Task {i}", team=self.team, created_by=self.user)
                
        url = reverse('task-list')
        response = self.client.get(url, {'page': 1})
        assert response.status_code == 200
        assert len(response.data['results']) == 10
        assert response.data['count'] == 15

    def test_stat(self):
        
        task1=Task.objects.create(title ='task1', team = self.team , created_by = self.user )
        task1=Task.objects.create(title = 'task2', team = self.team , created_by = self.user ) 
        url=reverse('task-statis')
        response=self.client.get(url)
        assert response.status_code==200
        assert len(response.data)==1
        assert response.data[0]['created_by__username']==self.user.username
        assert response.data[0]['task_count']==2

    def test_top_users(self):
        users=[]
        for i in range(6):
            u=User.objects.create_user(username=f"user{i}" , password='pass123')
            self.team.members.add(u)
            users.append(u)

    def test_top_users(self):
        """تست ۵ کاربر برتر (با چند کاربر)"""
        # شش کاربر میسازیم 
        users = []
        for i in range(6):
            u = User.objects.create_user(username=f'user{i}', password='Pass123')
            self.team.members.add(u)
            users.append(u)
        
        # برای هر کاربر، تعداد متفاوتی تسک میسازیم
        for i, u in enumerate(users):
            for j in range(i + 1):  # کاربر ۰: ۱ تسک، کاربر ۱: ۲ تسک، ...
                Task.objects.create(title=f"Task {i}-{j}", team=self.team, created_by=u)
        
        url = reverse('task-top-users')
        response = self.client.get(url)
        
        assert response.status_code == 200
        assert len(response.data) == 5  # ← فقط ۵ نفر برتر
        # کاربر با بیشترین تسک (user5 با ۶ تسک) باید اول باشد
        assert response.data[0]['created_by__username'] == 'user5'
        assert response.data[0]['task_count'] == 6

    def test_query_count(self):
        Task.objects.create(title='task1', team=self.team, created_by=self.user)
        Task.objects.create(title='task2', team=self.team, created_by=self.user)   
        url=reverse('task-list')

        with self.assertNumQueries(8):
            self.client.get(url)


    

    def test_send_task_reminder(self):
        """تست ارسال ایمیل یادآوری با Celery (با Mock)"""

        self.user.email='test@example.com'
        self.user.save()
        # ۱. یک تسک با assigned_to میسازیم
        task = Task.objects.create(
            title="Reminder Task",
            team=self.team,
            created_by=self.user,
            assigned_to=self.user,
        )
        
        # ۲. send_mail را Mock میکنیم
        with patch('tasks.tasks.send_mail') as mock_send_mail:
            # ۳. تسک Celery را مستقیم اجرا میکنیم (نه با .delay())
            from tasks.tasks import send_task_reminder
            result = send_task_reminder(task.id)
            print(f"result:{result}")
            
            # ۴. بررسی اینکه  send_mail صدا زده شده است
            mock_send_mail.assert_called_once()
            
            # ۵. بررسی اینکه که ایمیل به آدرس درست ارسال شده
            args, kwargs = mock_send_mail.call_args
            self.assertEqual(args[3], [self.user.email])  # ← آرگومان چهارم: لیست گیرندگان
    
    def test_filter_by_status(self):
        """تست فیلتر بر اساس وضعیت (با subTest)"""
        Task.objects.create(title='task1',team=self.team,created_by=self.user,status='todo')
        Task.objects.create(title='task2',team=self.team,created_by=self.user,status='todo')
        Task.objects.create(title='task3',team=self.team,created_by=self.user,status='done')
        cases=[('todo',2),('done',1),('in_progress',0)]
        for status, expected_count in cases:
            with self.subTest(status=status):
                url=reverse('task-list')
                response=self.client.get(url,{'status':status})
                assert response.status_code==200
                assert len(response.data['results'])==expected_count

    def test_send_task_reminder_not_found(self):
        """تست ارسال ایمیل برای تسک ناموجود"""
        from tasks.tasks import send_task_reminder
        result = send_task_reminder(99999)  # ID ناموجود
        assert "not found" in result.lower()


    def test_retrive_task(self):
        task= Task.objects.create(title='test task',team= self.team, created_by=self.user)
        url=reverse('task-detail', args=[task.id])
        response=self.client.get(url)
        assert response.status_code==200
        assert response.data['title']=='test task' 

    def test_update_task(self):
        task=Task.objects.create(title='test task',team=self.team, created_by=self.user)
        url=reverse('task-detail', args=[task.id])
        response=self.client.patch(url, {'title':'updated'}, format='json')
        assert response.status_code==200
        task.refresh_from_db()
        assert task.title == 'updated'


    def test_delete_task(self):
        task=Task.objects.create(title='test task',team=self.team, created_by=self.user)           
        url=reverse('task-detail',args=[task.id])
        response=self.client.delete(url)
        assert response.status_code==204
        assert Task.objects.count()==0



@pytest.mark.django_db
class TestTaskWithFixtures: 
    def test_create_task_with_fixtures(self,authenticated_client , team):
        url = reverse('task-list')
        data = {'title': 'new task', 'team': team.id}
        response =authenticated_client.post(url,data,format= 'json')
        assert response.status_code ==status.HTTP_201_CREATED



       
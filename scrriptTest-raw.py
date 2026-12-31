import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from tasks.models import Task
from teams.models import Team
from users.models import User
from django.db import connection


with connection.cursor() as cursor:# برای تست دستی نوشتم و بعدا حذف شود
    cursor.execute("""
        SELECT u.username, COUNT(t.id) AS task_count
        FROM tasks_task t
        INNER JOIN users_user u ON t.created_by_id = u.id
        GROUP BY u.username
        ORDER BY task_count DESC
    """)
    results = cursor.fetchall()
    print(results)

    #کاربر و تیم رامیسازیم 
user = User.objects.first()
team = Team.objects.first()

# چند تسک با status='done' و priority='high' میسازیم
for i in range(3):
    Task.objects.create(
        title=f"Done High Task {i}",
        team=team,
        created_by=user,
        status='done',
        priority='high'
    )

print("Tasks created!")
raw_tasks = Task.objects.raw(
    "SELECT * FROM tasks_task WHERE status = %s AND priority = %s",
    ['done', 'high']
)
for task in raw_tasks:
    print(task.title, task.status, task.priority)
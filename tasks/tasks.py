from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from .models import Task

@shared_task
def send_task_reminder(task_id):
    """
    ارسال ایمیل یادآوری برای یک تسک خاص.
    """
    try:
        task = Task.objects.get(id=task_id)
        if task.assigned_to and task.assigned_to.email:
            subject = f"Reminder: Task '{task.title}' is due soon"
            message = f"Hello {task.assigned_to.username},\n\nThis is a reminder for your task: {task.title}\nDeadline: {task.deadline}\n\nBest regards,\nTask Manager Team"
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [task.assigned_to.email],
                fail_silently=False,
            )
            return f"Reminder sent to {task.assigned_to.email}"
        return "No email to send"
    except Task.DoesNotExist:
        return "Task not found"
    except Exception as e:
        return f"Error: {str(e)}"
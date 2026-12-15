from rest_framework.response import Response
from rest_framework import viewsets, permissions
from .serializers import TaskSerializer, CommentSerializer
from tasks.models import Task, Comment
from drf_spectacular.utils import extend_schema
from django.core.cache import cache
from .tasks import send_task_reminder


# Create your views here.
class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Task.objects.filter(team__members=user)

    # این خط به Swagger می‌گوید که برای عملیات create از TaskSerializer استفاده کند
    @extend_schema(request=TaskSerializer, responses=TaskSerializer)
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


    def list(self, request, *args, **kwargs):
        # کلید کش بر اساس آیدی کاربر (تا هر کاربر کش خودش را ببیند)
        cache_key = f'tasks_list_{request.user.id}'
        
        # ۱. اول از کش بخوان
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)
        
        # ۲. اگر در کش نبود، از دیتابیس بخوان
        response = super().list(request, *args, **kwargs)
        
        # ۳. نتیجه را در کش ذخیره کن (برای ۶۰ ثانیه)
        cache.set(cache_key, response.data, timeout=60)
        
        return response   


    def perform_create(self, serializer):
        # ۱. تسک را ذخیره کن
        task = serializer.save(created_by=self.request.user)
        
        # ۲. اگر تسک به کسی اختصاص داده شده، ایمیل یادآوری بفرست
        if task.assigned_to:
            send_task_reminder.delay(task.id)

class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes =[permissions.IsAuthenticated]

    def get_queryset(self):
        user= self.request.user
        return Comment.objects.filter(Task__team__member= user)
            
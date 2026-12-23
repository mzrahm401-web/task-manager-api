from rest_framework.response import Response
from rest_framework import viewsets, permissions
from .serializers import TaskSerializer, CommentSerializer
from tasks.models import Task, Comment
from drf_spectacular.utils import extend_schema ,OpenApiParameter
from django.core.cache import cache
from .tasks import send_task_reminder
from .filters import TaskFilter
from django_filters.rest_framework import DjangoFilterBackend
from .pagination import TaskPagination
from rest_framework.throttling import ScopedRateThrottle



class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_class = TaskFilter
    filter_backends = [DjangoFilterBackend]
    pagination_class = TaskPagination
    #throttle_classes = [ScopedRateThrottle]
    #throttle_scope = 'tasks'
    def get_queryset(self):
        user = self.request.user
        return Task.objects.filter(team__members=user)

    @extend_schema(
        parameters=[
            OpenApiParameter(name='status', description='Filter by status', required=False, type=str),
            OpenApiParameter(name='priority', description='Filter by priority', required=False, type=str),
        ]
    )
    def list(self, request, *args, **kwargs):
    # ساخت کلید کش بر اساس user_id + پارامترهای فیلتر
        status = request.query_params.get('status', '')
        priority = request.query_params.get('priority', '')
        page = request.query_params.get('page', '1')
        page_size = request.query_params.get('page_size', '')
        cache_key = f'tasks_list_{request.user.id}_{status}_{priority}_{page}_{page_size}'
    
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)
    
        response = super().list(request, *args, **kwargs)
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
            
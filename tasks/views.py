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
from rest_framework.decorators import action
from django.db.models import Count
from rest_framework.filters import SearchFilter



class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_class = TaskFilter
    filter_backends = [DjangoFilterBackend, SearchFilter]
    pagination_class = TaskPagination
    search_fields = ['title', 'description']
    #throttle_classes = [ScopedRateThrottle]
    #throttle_scope = 'tasks'
    def get_queryset(self):
        user = self.request.user
        return Task.objects.filter(team__members=user).select_related('team', 'assigned_to', 'created_by').prefetch_related('comments')

    @extend_schema(
        summary= 'list all tasks',
        description= "Returns a paginated list of tasks. Supports filtering by status and priority.",
        parameters=[
            OpenApiParameter(name='status', description='Filter by status (todo, in_progress, done)', required=False, type=str),
            OpenApiParameter(name='priority', description='Filter by priority (low, medium, high)', required=False, type=str),
            OpenApiParameter(name='page', description='page number', required=False , type=int),
            OpenApiParameter(name='page_size', description='Number Of Items Per Page', required=False, type=int),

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

    extend_schema(
        summary='create a new task',
        description="Creates a new task in a team. Only members of the team can create tasks.",
        request=TaskSerializer,
        responses=TaskSerializer,
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(
    summary="Retrieve a task",
    description="Returns the details of a specific task.",
    responses=TaskSerializer,
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


    def perform_create(self, serializer):
        # ۱. تسک را ذخیره کن
        task = serializer.save(created_by=self.request.user)
        
        # ۲. اگر تسک به کسی اختصاص داده شده، ایمیل یادآوری بفرست
        if task.assigned_to:
            send_task_reminder.delay(task.id)

    @extend_schema(
        summary="Task statistics",
        description="Returns task count per user",
        responses={200: dict},
        )
    @action(detail=False , methods=['get'])
    def statis(self, request):
        """گزارش تعداد تسک‌های هر کاربر در تیم‌های کاربر جاری"""
        user =request.user
        tasks_statis =Task.objects.filter(team__members= user).values('created_by__username').annotate(task_count = Count('id')).order_by('-task_count') 
        return Response(tasks_statis)

    @action(detail=False ,methods=['get'])
    def raw_stat(self, request):
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("""

                select u.username , Count(t.id) as task_count
                from tasks_task t
                inner join users_user u on t.created_by_id = u.id 
                inner join teams_team_members tm on t.team_id = tm.team_id
                where tm.user_id = %s
                group by u.username
                order by task_count DESC """ , [request.user.id])
            results= cursor.fetchall()
        data=[{'username':row[0], 'task_count':row[1]} for row in results]
        return Response(data)  

    @action(detail=False, methods=['get'])
    def top_users(self, request):
        """ پنج کاربر با بیشترین تسک"""
        user=request.user
        top_user_tasks=Task.objects.filter(team__members=user).values('created_by__username').annotate(task_count=Count('id')).order_by('-task_count')[:5]
        return Response(top_user_tasks)
        

       


    
class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes =[permissions.IsAuthenticated]

    def get_queryset(self):
        user= self.request.user
        return Comment.objects.filter(Task__team__member= user)
            
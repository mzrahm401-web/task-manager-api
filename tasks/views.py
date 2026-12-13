
from rest_framework import viewsets, permissions
from .serializers import TaskSerializer, CommentSerializer
from tasks.models import Task, Comment
from drf_spectacular.utils import extend_schema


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

    

class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes =[permissions.IsAuthenticated]

    def get_queryset(self):
        user= self.request.user
        return Comment.objects.filter(Task__team__member= user)
            
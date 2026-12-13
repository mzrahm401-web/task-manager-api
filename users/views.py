
from rest_framework import viewsets, permissions
from .models import User
from .serializers import UserSerializer,RegisterSerializer
from rest_framework.response import Response
from rest_framework import status
from drf_spectacular.utils import extend_schema




class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.action =='create':
            return [permissions.AllowAny()]
        return super().get_permissions()  


    def get_serializer_class(self):
        if self.action == 'create':
            return RegisterSerializer
        return UserSerializer
    @extend_schema(request=RegisterSerializer, responses=UserSerializer)
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({'message': 'user created successfully', 'user_id':user.id}, status=status.HTTP_201_CREATED)
    
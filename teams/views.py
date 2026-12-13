from django.shortcuts import render
from rest_framework import viewsets,permissions
from .models import Team
from .serializers import TeamSerializer

# Create your views here.


class TeamViewSet(viewsets.ModelViewSet):
    serializer_class= TeamSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Team.objects.all()

    def get_queryset(self):
        user= self.request.user
        return Team.objects.filter(members = user)
        
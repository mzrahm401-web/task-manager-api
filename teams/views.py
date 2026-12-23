from django.shortcuts import render
from rest_framework import viewsets,permissions ,status
from .models import Team ,User
from .serializers import TeamSerializer
from .permissions import IsTeamCreator
from rest_framework.decorators import action
from rest_framework.response import Response

# Create your views here.


class TeamViewSet(viewsets.ModelViewSet):
    serializer_class= TeamSerializer
    permission_classes = [permissions.IsAuthenticated ,IsTeamCreator]
    queryset = Team.objects.all()

    def get_queryset(self):
        user= self.request.user
        return Team.objects.filter(members = user)
    
    @action(detail=True , methods=['POST'])
    def add_member(self , request , pk=None):
        team = self.get_object()
        if team.created_by != request.user :
            return Response(
                {'error': 'Only the team creator can add members.'} ,
                status.HTTP_403_FORBIDDEN
            )

        user_id = request.data.get('user_id')
        if not user_id :
            return Response({'error! user id is required'} , status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist :
            return Response ({" error : user not found"},status.HTTP_404_NOT_FOUND)

        team.members.add(user)
        return Response({'status': 'member aded' , ' user' : user.username} , status.HTTP_200_OK)

from django.db import transaction
from rest_framework import serializers

from users.serializers import UserSerializer

from .models import Team


class TeamSerializer(serializers.ModelSerializer):
    members_details = UserSerializer(source='members', many=True, read_only=True)
    created_by_details = UserSerializer(source='created_by', read_only=True)
    
    class Meta:
        model = Team
        fields = [
            'id', 'name', 'description', 
            'members_details',  # فقط نمایش، نه نوشتن
            'created_by_details', 
            'created_at'
                ]
        read_only_fields = ['id', 'created_by', 'created_at']
        extra_kwargs = {
            'name': {'help_text': 'The name of the team (must be unique).'},
            'description': {'help_text': 'A brief description of the team.'},
                        }

    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['created_by'] = request.user
        with transaction.atomic():
            team = Team.objects.create(**validated_data)
        
            team.members.add(request.user)
          
        return team
     
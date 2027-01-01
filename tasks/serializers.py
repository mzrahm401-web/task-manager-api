from django.utils import timezone
from rest_framework import serializers

from teams.serializers import TeamSerializer
from users.serializers import UserSerializer

from .models import Comment, Task


class CommentSerializer(serializers.ModelSerializer):
    auther_details = UserSerializer(source= 'auther', read_only = True)
    class Meta:
        model = Comment
        fields = ['id', 'task', 'auther', 'auther_details', 'created_at','body']
        read_only_fields= ['id', 'auther','created_at']

    def create(self, validated_data):
      request = self.context.get('request')
      validated_data['auther']=request.user
      return Comment.objects.create(**validated_data)  


class TaskSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    assigned_to_details = UserSerializer(source='assigned_to', read_only=True)
    created_by_details = UserSerializer(source='created_by', read_only=True)
    team_details = TeamSerializer(source='team', read_only=True)
    days_until_deadline = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description','team', 'team_details', 'assigned_to',
            'assigned_to_details',
            'status', 'priority', 'deadline',
            'created_by', 'created_by_details', 'created_at', 'updated_at',
            'comments',
            'days_until_deadline'
                ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']

    def get_days_until_deadline(self, obj):
        if obj.deadline :
            delta = obj.deadline - timezone.now() 
            return delta.days
        return None   


    def create(self, validated_data):
            request=self.context.get('request')
            validated_data['created_by']=request.user
            return Task.objects.create(**validated_data) 

    def validate_team(self, value):
        request = self.context.get('request')
        if request and not value.members.filter(id=request.user.id).exists():
            raise serializers.ValidationError("You are not a member of this team.")
        return value
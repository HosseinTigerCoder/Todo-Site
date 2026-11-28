from rest_framework.serializers import ModelSerializer
from rest_framework import serializers
from core.models import Task
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class TaskSerilizer(ModelSerializer):
    created_at = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S',read_only=True)

    class Meta:
        model = Task
        fields = ['id','user','title','reminder_date','status','created_at']
        read_only_fields = ['id','created_at','user']

class RegisterSerializer(ModelSerializer):
    password = serializers.CharField(write_only=True,min_length=8,validators=[validate_password])
    email = serializers.EmailField(required=False)
    
    class Meta:
        model = User
        fields = ['phone','email','fullname','password']

    def create(self, validated_data):
        user = User.objects.create_user(
            phone = validated_data['phone'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user
    
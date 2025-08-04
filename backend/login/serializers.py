from rest_framework import serializers
from django.contrib.auth.models import User
# Dono apps se serializers import karen


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'email' , 'first_name', 'last_name']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        # Using create_user to handle password hashing
        return User.objects.create_user(**validated_data)
    

class LoginSerializers(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
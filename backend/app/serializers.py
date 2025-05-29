from rest_framework import serializers
from .models import Profile
from django.contrib.auth.models import User


class ProfileSerializers(serializers.ModelSerializer):
  class Meta:
    model = Profile
    fields = '__all__'

class LoginSerializers(serializers.Serializer):
  username = serializers.CharField(required = True)
  password = serializers.CharField(required=True , write_only = True)



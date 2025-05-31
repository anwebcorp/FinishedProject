from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile
from datetime import date
from dateutil.relativedelta import relativedelta


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'email' , 'first_name', 'last_name']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class ProfileSerializers(serializers.ModelSerializer):
    user = UserSerializer()
    time_since_joining = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = '__all__'

    def get_time_since_joining(self, obj):
        if not obj.joining_date:
            return "Joining date not set"

        today = date.today()
        diff = relativedelta(today, obj.joining_date)

        years = diff.years
        months = diff.months
        days = diff.days

        return f"It has been {years} years, {months} months, and {days} days since the joining date."

    def create(self, validated_data):
        user_data = validated_data.pop('user', None)
        if user_data:
            user = User.objects.create_user(**user_data)
            profile = Profile.objects.create(user=user, **validated_data)
            return profile
        raise serializers.ValidationError({"user": "User data is required to create profile."})

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', None)

        if user_data:
            user = instance.user
            user.username = user_data.get('username', user.username)
            user.email = user_data.get('email', user.email)
            if user_data.get('password'):
                user.set_password(user_data['password'])
            user.save()

        # Update Profile fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class LoginSerializers(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)

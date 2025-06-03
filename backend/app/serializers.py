from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile , EmployeeDocument
from datetime import date
from dateutil.relativedelta import relativedelta # type: ignore
import json # <--- ADD THIS IMPORT


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password', 'email' , 'first_name', 'last_name']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        # Using create_user to handle password hashing
        return User.objects.create_user(**validated_data)
    
class EmployeeDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmployeeDocument
        fields = ['id', 'profile' , 'document_image', 'caption', 'uploaded_at']    

class ProfileSerializers(serializers.ModelSerializer):
    user = UserSerializer(required=False)
    time_since_joining = serializers.SerializerMethodField()
    documents = EmployeeDocumentSerializer(many = True , read_only = True)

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
        # Access raw data from request
        user_data_raw = self.initial_data.get('user')
        user_data = None

        if user_data_raw:
            try:
                # Attempt to parse the 'user' field as JSON
                user_data = json.loads(user_data_raw)
            except json.JSONDecodeError:
                # If it's not a valid JSON string (e.g., if application/json was sent),
                # it might already be a dictionary. Handle this case, though unlikely with FormData.
                user_data = user_data_raw
        
        # Remove 'user' from validated_data because we are handling its creation separately
        # DRF might try to process the string 'user' if not explicitly removed.
        validated_data.pop('user', None)

        if user_data:
            # Validate user_data using the UserSerializer
            user_serializer = UserSerializer(data=user_data)
            user_serializer.is_valid(raise_exception=True) # Validate and raise errors if invalid
            user = user_serializer.save() # Create the User instance

            # Create the Profile instance, linking to the newly created User
            profile = Profile.objects.create(user=user, **validated_data)
            return profile
        raise serializers.ValidationError({"user": "User data is required to create profile."})

    def update(self, instance, validated_data):
        # Similar logic for handling 'user' data during updates
        user_data_raw = self.initial_data.get('user')
        user_data = None
        if user_data_raw:
            try:
                user_data = json.loads(user_data_raw)
            except json.JSONDecodeError:
                user_data = user_data_raw # Should be a dictionary if parsed by DRF

        validated_data.pop('user', None) # Pop to avoid conflicts

        if user_data:
            user = instance.user
            # Pass instance to update existing user
            user_serializer = UserSerializer(instance=user, data=user_data, partial=True) # partial=True for partial updates
            user_serializer.is_valid(raise_exception=True)
            user_serializer.save()

        # Update Profile fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class LoginSerializers(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
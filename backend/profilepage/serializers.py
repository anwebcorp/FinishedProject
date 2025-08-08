from rest_framework import serializers
from .models import Profile , EmployeeDocument
from datetime import date
from django.contrib.auth.models import User
from dateutil.relativedelta import relativedelta 
import json 
from login.serializers import UserSerializer
from payment.models import PaymentMonth
from .models import Supplier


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
        user_data_raw = self.initial_data.get('user')
        user_data = None

        if isinstance(user_data_raw, str):
            try:
                user_data = json.loads(user_data_raw)
            except json.JSONDecodeError:
                raise serializers.ValidationError({"user": "Invalid JSON format for user data."})
        else:
            user_data = user_data_raw
        
        validated_data.pop('user', None)

        if user_data:
            user_serializer = UserSerializer(data=user_data)
            user_serializer.is_valid(raise_exception=True)
            user = user_serializer.save()

            profile = Profile.objects.create(user=user, **validated_data)
            return profile
        raise serializers.ValidationError({"user": "User data is required to create profile."})

    def update(self, instance, validated_data):
        user_data_raw = self.initial_data.get('user')
        user_data = None
        if user_data_raw:
            try:
                user_data = json.loads(user_data_raw)
            except json.JSONDecodeError:
                user_data = user_data_raw
        
        validated_data.pop('user', None)

        if user_data:
            user = instance.user
            user_serializer = UserSerializer(instance=user, data=user_data, partial=True)
            user_serializer.is_valid(raise_exception=True)
            user_serializer.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class SupplierSerializer(serializers.ModelSerializer):
    user = UserSerializer(required=False)
    
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'cnic', 'contact_number', 'contact_person', 'address', 'profile_image', 'user']

    def create(self, validated_data):
        user_data = validated_data.pop('user')
        if not user_data:
            raise serializers.ValidationError({"user": "User data is required to create a supplier."})
        
        user_serializer = UserSerializer(data=user_data)
        user_serializer.is_valid(raise_exception=True)
        user = user_serializer.save()
        
        supplier = Supplier.objects.create(user=user, **validated_data)
        return supplier

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', None)
        if user_data:
            user = instance.user
            user_serializer = UserSerializer(instance=user, data=user_data, partial=True)
            user_serializer.is_valid(raise_exception=True)
            user_serializer.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
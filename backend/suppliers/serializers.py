# app/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import PaymentMaterialDetails, PaymentTransaction
from suppliers.models import Supplier
from django.db import transaction
import os
from django.conf import settings

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True, 'required': False},
            'email': {'required': True},
        }
        read_only_fields = ['id']

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        if password:
            instance.set_password(password)

        new_username = validated_data.get('username', instance.username)
        if new_username != instance.username:
            if User.objects.filter(username=new_username).exists():
                raise serializers.ValidationError({"username": "A user with that username already exists."})

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance


class SupplierSerializer(serializers.ModelSerializer):
    user = UserSerializer(required=True)
    profile_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Supplier
        fields = ['id', 'user', 'name', 'cnic', 'contact_number', 'profile_image', 'is_active', 'profile_image_url']
        read_only_fields = ['is_active']
        extra_kwargs = {
            'profile_image': {'required': False, 'allow_null': True}
        }

    def get_profile_image_url(self, obj):
        if obj.profile_image and hasattr(obj.profile_image, 'url'):
            return obj.profile_image.url
        return None

    def create(self, validated_data):
        user_data = validated_data.pop('user')

        if User.objects.filter(username=user_data.get('username')).exists():
            raise serializers.ValidationError({"user": {"username": ["A user with that username already exists."]}})

        password = user_data.pop('password', None)
        user = User.objects.create(**user_data)
        if password:
            user.set_password(password)
        user.save()

        supplier = Supplier.objects.create(user=user, **validated_data)

        return supplier

    def update(self, instance, validated_data):
        with transaction.atomic():
            user_data = validated_data.pop('user', None)
            new_profile_image = validated_data.pop('profile_image', None)

            # Update Supplier fields first
            for attr, value in validated_data.items():
                setattr(instance, attr, value)

            # Handle profile image update
            if new_profile_image is not None:
                # Delete old image if it exists
                if instance.profile_image:
                    old_image_path = os.path.join(settings.MEDIA_ROOT, str(instance.profile_image))
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                instance.profile_image = new_profile_image

            # Handle profile image deletion (when profile_image is explicitly set to None)
            elif 'profile_image' in validated_data and validated_data['profile_image'] is None:
                if instance.profile_image:
                    old_image_path = os.path.join(settings.MEDIA_ROOT, str(instance.profile_image))
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                instance.profile_image = None

            # Update nested user fields
            if user_data:
                user_serializer = self.fields['user']
                user_serializer.update(instance.user, user_data)

            instance.save()

        return instance


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ['id', 'paid_by_company', 'note', 'receipt_image', 'paid_on']
        read_only_fields = ['paid_on']

class PaymentMaterialDetailsSerializer(serializers.ModelSerializer):
    transactions = PaymentTransactionSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)

    class Meta:
        model = PaymentMaterialDetails
        fields = ['id', 'supplier', 'supplier_name', 'material_name',
                  'total_quantity', 'rate_per_unit', 'total_amount',
                  'remaining_amount', 'note', 'bill_image', 'status',
                  'created_at', 'transactions']
        read_only_fields = ['total_amount', 'remaining_amount', 'status', 'created_at']
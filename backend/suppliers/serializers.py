# app/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import PaymentMaterialDetails, PaymentTransaction
from profilepage.models import Supplier


# Yeh serializer User model ke liye banaya hai
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']
        read_only_fields = ['username'] # Admin hi username create karega, update nahi hoga

class SupplierSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True) # Nested User details dikhane ke liye
    
    class Meta:
        model = Supplier
        fields = ['user', 'name' , 'cnic', 'contact_number', 'profile_image', 'is_active']
        read_only_fields = ['is_active']

    def create(self, validated_data):
        user_data = self.context['request'].data.pop('user', None)
        
        # User banate waqt sirf username, password, first_name etc. pass karen ge
        user = User.objects.create_user(**user_data)
        
        # Supplier banate waqt use user se link kar den ge
        supplier = Supplier.objects.create(user=user, **validated_data)
        return supplier

class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ['id', 'paid_by_company', 'note', 'receipt_image', 'paid_on']
        read_only_fields = ['paid_on']

class PaymentMaterialDetailsSerializer(serializers.ModelSerializer):
    # PaymentTransactions ko iske andar nested show karne ke liye
    transactions = PaymentTransactionSerializer(many=True, read_only=True)
    # Admin ke liye Supplier ka naam dikhane ke liye
    supplier_name = serializers.CharField(source='supplier.user.first_name', read_only=True)

    class Meta:
        model = PaymentMaterialDetails
        fields = ['id', 'supplier', 'supplier_name', 'material_name', 
                  'total_quantity', 'rate_per_unit', 'total_amount', 
                  'remaining_amount', 'note', 'bill_image', 'status', 
                  'created_at', 'transactions']
        read_only_fields = ['total_amount', 'remaining_amount', 'status', 'created_at']
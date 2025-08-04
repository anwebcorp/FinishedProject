# app/views.py
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, ListCreateAPIView, RetrieveUpdateDestroyAPIView, CreateAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models import Sum
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied, NotFound

from .models import PaymentMaterialDetails, PaymentTransaction
from suppliers.models import Supplier
from .serializers import (
    SupplierSerializer, 
    PaymentMaterialDetailsSerializer, 
    PaymentTransactionSerializer,
    UserSerializer
)

# Custom Permissions (Yeh same rahen gi)
class IsSupplier(IsAuthenticated):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return hasattr(request.user, 'supplier_profile')

class IsAdminOrReadOnly(IsAdminUser):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return super().has_permission(request, view)


# Views for Supplier Management (Admin Only) - NO CHANGE
# ... [SupplierCreateAPIView, SupplierListAPIView, SupplierDetailAPIView] ...
class SupplierCreateAPIView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, *args, **kwargs):
        user_data = request.data.get('user', {})
        username = user_data.get('username')
        password = user_data.get('password')
        first_name = user_data.get('first_name', '') 
        last_name = user_data.get('last_name', '')   
        email = user_data.get('email', '') 
        
        if not username or not password:
            return Response(
                {"detail": "Username and password are required for new supplier."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.create_user(username=username, password=password , first_name=first_name , last_name=last_name , email=email)
            supplier_serializer = SupplierSerializer(data=request.data)
            supplier_serializer.is_valid(raise_exception=True)
            supplier_serializer.save(user=user)
            return Response(supplier_serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            if user:
                user.delete()
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class SupplierListAPIView(ListAPIView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAdminUser]

class SupplierDetailAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAdminUser]


class SupplierProfileAPIView(RetrieveAPIView):
    serializer_class = SupplierSerializer
    permission_classes = [IsSupplier]

    def get_object(self):
        return self.request.user.supplier_profile    

# Views for PaymentMaterialDetails (Corrected Logic)

# Naya view: Sirf PaymentMaterialDetails ko list karne ke liye
class PaymentMaterialDetailsListAPIView(generics.ListAPIView):
    """
    Retrieves a list of payment material details.
    Admin sees all records. Supplier sees only their own.
    """
    serializer_class = PaymentMaterialDetailsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_staff:
            return PaymentMaterialDetails.objects.all().order_by('-created_at')
        
        elif hasattr(user, 'supplier_profile'):
            return PaymentMaterialDetails.objects.filter(supplier=user.supplier_profile).order_by('-created_at')
            
        return PaymentMaterialDetails.objects.none()

class PaymentMaterialDetailsCreateAPIView(generics.CreateAPIView):
    """
    Allows admin to create a new payment material detail record.
    """
    queryset = PaymentMaterialDetails.objects.all()
    serializer_class = PaymentMaterialDetailsSerializer
    permission_classes = [permissions.IsAdminUser]

class PaymentMaterialDetailsRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieves, updates, or deletes a specific payment detail.
    Admin can perform all actions. Suppliers can only retrieve their own record.
    """
    queryset = PaymentMaterialDetails.objects.all()
    serializer_class = PaymentMaterialDetailsSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        obj = super().get_object()
        user = self.request.user
        
        if user.is_staff:
            return obj
            
        elif hasattr(user, 'supplier_profile') and obj.supplier == user.supplier_profile:
            return obj
            
        raise PermissionDenied("You do not have permission to access this.")
    
# --- Nested Transaction Views ---

class PaymentTransactionNestedListCreateAPIView(generics.ListCreateAPIView):
    """
    Lists all transactions for a specific payment or creates a new one.
    Admins can see all and create new transactions. Suppliers can only see their own transactions.
    """
    serializer_class = PaymentTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        payment_pk = self.kwargs.get('payment_pk')
        user = self.request.user
        
        try:
            payment_detail = PaymentMaterialDetails.objects.get(pk=payment_pk)
        except PaymentMaterialDetails.DoesNotExist:
            raise NotFound("Payment details not found.")
            
        if user.is_staff:
            return PaymentTransaction.objects.filter(payment_detail=payment_detail).order_by('-paid_on')
            
        elif hasattr(user, 'supplier_profile') and payment_detail.supplier == user.supplier_profile:
            return PaymentTransaction.objects.filter(payment_detail=payment_detail).order_by('-paid_on')
            
        return PaymentTransaction.objects.none()

    def perform_create(self, serializer):
        if not self.request.user.is_staff:
            raise PermissionDenied("Only admin can create transactions.")
            
        payment_pk = self.kwargs.get('payment_pk')
        try:
            payment_detail = PaymentMaterialDetails.objects.get(pk=payment_pk)
        except PaymentMaterialDetails.DoesNotExist:
            raise NotFound("Payment details not found.")
            
        serializer.save(payment_detail=payment_detail)

class PaymentTransactionNestedRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieves, updates, or deletes a specific transaction for a specific payment.
    Admin can perform all actions. Suppliers can only retrieve their own record.
    """
    queryset = PaymentTransaction.objects.all()
    serializer_class = PaymentTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        payment_pk = self.kwargs.get('payment_pk')
        return PaymentTransaction.objects.filter(payment_detail_id=payment_pk)
        
    def get_object(self):
        obj = super().get_object()
        user = self.request.user
        
        if user.is_staff:
            return obj
            
        elif hasattr(user, 'supplier_profile') and obj.payment_detail.supplier == user.supplier_profile:
            if self.request.method in ['PUT', 'PATCH', 'DELETE']:
                raise PermissionDenied("You do not have permission to update or delete this transaction.")
            return obj
            
        raise PermissionDenied("You do not have permission to access this.")
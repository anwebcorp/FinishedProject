# login/views.py

from django.shortcuts import render
from rest_framework.views import APIView
# Dono apps se models aur serializers import karen
from suppliers.models import Supplier
from suppliers.serializers import SupplierSerializer
from profilepage.models import Profile , EmployeeDocument
from profilepage.serializers import ProfileSerializers , EmployeeDocumentSerializer
from .serializers import LoginSerializers
from django.contrib.auth import authenticate
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
# Create your views here.


class CustomJWTLoginView(APIView):
    """
    Custom login view that returns JWT token and profile info in one response.
    Handles Admin, Supplier, and Employee profiles.
    """

    def post(self, request):
        serializer = LoginSerializers(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)

        if not user:
            return Response({'msg': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        tokens = {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
        
        # Check for Staff user (Admin)
        if user.is_staff:
            all_profiles = {
                'suppliers': SupplierSerializer(Supplier.objects.all(), many=True).data,
                'employees': ProfileSerializers(Profile.objects.all(), many=True).data,
            }
            return Response({
                'msg': 'Admin Login Successful',
                'tokens': tokens,
                'data': all_profiles
            }, status=status.HTTP_200_OK)

        # Check for Supplier
        elif hasattr(user, 'supplier_profile'):
            supplier_profile = user.supplier_profile
            serialized_supplier = SupplierSerializer(supplier_profile)
            return Response({
                'msg': 'Supplier Login Successful',
                'tokens': tokens,
                'profile': serialized_supplier.data
            }, status=status.HTTP_200_OK)
            
        # Check for Employee (using your existing Profile model)
        try:
            profile = Profile.objects.get(user=user)
            serialized = ProfileSerializers(profile)
            return Response({
                'msg': 'Employee Login Successful',
                'tokens': tokens,
                'profile': serialized.data
            }, status=status.HTTP_200_OK)
        except Profile.DoesNotExist:
            return Response({
                'msg': 'Profile not found for this user. Please contact the administrator.'
            }, status=status.HTTP_404_NOT_FOUND)
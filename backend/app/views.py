from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.decorators import authentication_classes, permission_classes
from django.contrib.auth import authenticate

# Crucial import for RefreshToken
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Profile , EmployeeDocument
from .serializers import ProfileSerializers, LoginSerializers , EmployeeDocumentSerializer


class CustomJWTLoginView(APIView):
    """
    Custom login view that returns JWT token and profile info in one response.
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

        # Staff user (return all profiles)
        if user.is_staff:
            profiles = Profile.objects.all()
            serialized = ProfileSerializers(profiles, many=True)
            return Response({
                'msg': 'Admin Login Successful',
                'token': tokens,
                'profiles': serialized.data
            }, status=status.HTTP_200_OK)

        # Normal user (return own profile)
        try:
            profile = Profile.objects.get(user=user)
            serialized = ProfileSerializers(profile)
            return Response({
                'msg': 'User Login Successful',
                'token': tokens,
                'profile': serialized.data
            }, status=status.HTTP_200_OK)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class ProtectedProfileView(APIView):
    """
    Protected view to return logged-in user's profile.
    """

    def get(self, request):
        user = request.user
        try:
            profile = Profile.objects.get(user=user)
            serialized = ProfileSerializers(profile)
            return Response({
                'msg': 'Protected profile data',
                'profile': serialized.data
            }, status=status.HTTP_200_OK)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class AdminCreateEmployeeView(APIView):
    """
    Only Admin can create new employee with user.
    """

    def post(self, request):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can create employees'}, status=status.HTTP_403_FORBIDDEN)

        serializer = ProfileSerializers(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Employee created successfully', 'employee': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class AdminUpdateEmployeeView(APIView):
    """
    Only Admin can update an employee by ID.
    Handles both PUT (full update) and PATCH (partial update).
    """

    def put(self, request, pk):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can update employees'}, status=status.HTTP_403_FORBIDDEN)

        try:
            profile = Profile.objects.get(pk=pk)
        except Profile.DoesNotExist:
            return Response({'msg': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)

        # For PUT, we expect a full representation
        serializer = ProfileSerializers(profile, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Employee updated successfully', 'employee': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can update employees'}, status=status.HTTP_403_FORBIDDEN)

        try:
            profile = Profile.objects.get(pk=pk)
        except Profile.DoesNotExist:
            return Response({'msg': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)

        # For PATCH, use partial=True for partial updates
        serializer = ProfileSerializers(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Employee updated successfully', 'employee': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

#documents added, get and post
    
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class EmployeeDocumentListCreateView(APIView):
    """
    Admin can upload documents, employees can only view their own documents.
    """

    def get(self, request, profile_id):
        user = request.user

        # Agar user staff nahi hai, to sirf apna profile_id dekh sakta hai
        if not user.is_staff:
            try:
                own_profile = Profile.objects.get(user=user)
                if own_profile.id != profile_id:
                    return Response({'msg': 'Unauthorized access'}, status=status.HTTP_403_FORBIDDEN)
            except Profile.DoesNotExist:
                return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

        # Get documents for that profile
        try:
            profile = Profile.objects.get(pk=profile_id)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

        documents = profile.documents.all()
        serializer = EmployeeDocumentSerializer(documents, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, profile_id):
        # Sirf admin add kar sakta hai
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can add documents'}, status=status.HTTP_403_FORBIDDEN)

        try:
            profile = Profile.objects.get(pk=profile_id)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['profile'] = profile.id
        serializer = EmployeeDocumentSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Document uploaded successfully', 'document': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)    
    

#delete and update    
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class AdminUpdateDeleteDocumentView(APIView):
    """
    Admin can update or delete a document.
    """

    def put(self, request, doc_id):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can update documents'}, status=status.HTTP_403_FORBIDDEN)

        try:
            document = EmployeeDocument.objects.get(pk=doc_id)
        except EmployeeDocument.DoesNotExist:
            return Response({'msg': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = EmployeeDocumentSerializer(document, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Document updated', 'document': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, doc_id):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can delete documents'}, status=status.HTTP_403_FORBIDDEN)

        try:
            document = EmployeeDocument.objects.get(pk=doc_id)
            document.delete()
            return Response({'msg': 'Document deleted'}, status=status.HTTP_204_NO_CONTENT)
        except EmployeeDocument.DoesNotExist:
            return Response({'msg': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

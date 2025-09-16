from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import GenerateDemand
from .serializers import DemandSerializer
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView
from django.contrib.auth.models import User

# Users for each role
GENERATORS = ["generator"]
RECOMMENDERS = ["recommender"]
APPROVERS = ["approver"]
FINANCE = ["finance"]

# 1. Create Demand
class DemandCreateView(generics.CreateAPIView):
    queryset = GenerateDemand.objects.all()
    serializer_class = DemandSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        if user.username not in GENERATORS:
            raise PermissionDenied("Only generator can create demand.")
        serializer.save(created_by=user)


# 2. Inbox (role-based)
class InboxListView(generics.ListAPIView):
    serializer_class = DemandSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # Generator sees only their own demands
        if user.username in GENERATORS:
            return GenerateDemand.objects.filter(created_by=user)

        # Allow recommenders, approvers, finance, and superusers to see all demands
        # This provides a complete history view for management and admin roles.
        elif user.username in RECOMMENDERS or user.username in APPROVERS or user.username in FINANCE or user.is_superuser:
            return GenerateDemand.objects.all()
        
        return GenerateDemand.objects.none()

# 3. Update Status / Actions (Fixed for POST method)
class DemandUpdateStatusView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        id = request.data.get('id')
        new_status = request.data.get("status")
        reason = request.data.get("reason", "")
        current_user = request.user
        user = current_user.username
        try:
            demand = GenerateDemand.objects.get(id=id)
        except GenerateDemand.DoesNotExist:
            return Response({"error": "Demand not found."}, status=status.HTTP_404_NOT_FOUND)

        # Recommender actions
        if demand.status == "generated" and new_status == "recommended":
            if user not in RECOMMENDERS:
                return Response({"error": "Only recommender can recommend."}, status=status.HTTP_403_FORBIDDEN)
            demand.status = "recommended"
            demand.recommended_at = timezone.now()
            demand.recommended_by = current_user

        elif demand.status == "generated" and new_status == "rejected":
            if user not in RECOMMENDERS:
                return Response({"error": "Only recommender can reject."}, status=status.HTTP_403_FORBIDDEN)
            if not reason:
                return Response({"error": "Reason required for rejection."}, status=status.HTTP_400_BAD_REQUEST)
            demand.status = "rejected"
            demand.reason = reason
            demand.rejected_at = timezone.now()
            demand.rejected_by = current_user

        # Approver actions
        elif demand.status == "recommended" and new_status == "approved":
            if user not in APPROVERS:
                return Response({"error": "Only approver can approve."}, status=status.HTTP_403_FORBIDDEN)
            demand.status = "approved"
            demand.approved_at = timezone.now()
            demand.approved_by = current_user

        elif demand.status == "recommended" and new_status == "rejected":
            if user not in APPROVERS:
                return Response({"error": "Only approver can reject."}, status=status.HTTP_403_FORBIDDEN)
            if not reason:
                return Response({"error": "Reason required for rejection."}, status=status.HTTP_400_BAD_REQUEST)
            demand.status = "rejected"
            demand.reason = reason
            demand.rejected_at = timezone.now()
            demand.rejected_by = current_user

        # Finance actions
        elif demand.status == "approved" and new_status == "payment_released":
            if user not in FINANCE:
                return Response({"error": "Only finance can release payment."}, status=status.HTTP_403_FORBIDDEN)
            demand.status = "payment_released"
            demand.payment_released_at = timezone.now()
            demand.payment_released_by = current_user

        else:
            return Response({"error": "Invalid action for your role."}, status=status.HTTP_400_BAD_REQUEST)

        demand.save()
        serializer = DemandSerializer(demand)
        return Response(serializer.data, status=status.HTTP_200_OK)
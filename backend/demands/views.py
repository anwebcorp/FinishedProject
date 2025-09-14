from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import GenerateDemand
from .serializers import DemandSerializer
from rest_framework.exceptions import PermissionDenied

# Users for each role
GENERATORS = ["fiazstores123"]
RECOMMENDERS = ["danial@512"]
APPROVERS = ["GRasool799"]
FINANCE = ["fahad_ali90"]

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
        user = self.request.user.username

        if user in GENERATORS:
            return GenerateDemand.objects.filter(created_by=self.request.user)

        elif user in RECOMMENDERS:
            return GenerateDemand.objects.filter(status="generated")

        elif user in APPROVERS:
            return GenerateDemand.objects.filter(status="recommended")

        elif user in FINANCE:
            return GenerateDemand.objects.filter(status="approved")

        else:
            return GenerateDemand.objects.none()


# 3. Update Status / Actions
class DemandUpdateStatusView(generics.UpdateAPIView):
    queryset = GenerateDemand.objects.all()
    serializer_class = DemandSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        demand = self.get_object()
        new_status = request.data.get("status")
        reason = request.data.get("reason", "")
        user = request.user.username
        current_user = request.user

        # Generator cannot update once created
        if user in GENERATORS:
            return Response({"error": "Generator cannot update demand."}, status=403)

        # Recommender actions
        if demand.status == "generated" and new_status == "recommended":
            if user not in RECOMMENDERS:
                return Response({"error": "Only recommender can recommend."}, status=403)
            demand.status = "recommended"
            demand.recommended_at = timezone.now()
            demand.recommended_by = current_user

        elif demand.status == "generated" and new_status == "rejected":
            if user not in RECOMMENDERS:
                return Response({"error": "Only recommender can reject."}, status=403)
            if not reason:
                return Response({"error": "Reason required for rejection."}, status=400)
            demand.status = "rejected"
            demand.reason = reason
            demand.rejected_at = timezone.now()
            demand.rejected_by = current_user

        # Approver actions
        elif demand.status == "recommended" and new_status == "approved":
            if user not in APPROVERS:
                return Response({"error": "Only approver can approve."}, status=403)
            demand.status = "approved"
            demand.approved_at = timezone.now()
            demand.approved_by = current_user

        elif demand.status == "recommended" and new_status == "rejected":
            if user not in APPROVERS:
                return Response({"error": "Only approver can reject."}, status=403)
            if not reason:
                return Response({"error": "Reason required for rejection."}, status=400)
            demand.status = "rejected"
            demand.reason = reason
            demand.rejected_at = timezone.now()
            demand.rejected_by = current_user

        # Finance actions
        elif demand.status == "approved" and new_status == "payment_released":
            if user not in FINANCE:
                return Response({"error": "Only finance can release payment."}, status=403)
            demand.status = "payment_released"
            demand.payment_released_at = timezone.now()
            demand.payment_released_by = current_user

        else:
            return Response({"error": "Invalid action for your role."}, status=400)

        demand.save()
        serializer = self.get_serializer(demand)
        return Response(serializer.data)

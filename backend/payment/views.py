from rest_framework import generics, permissions
from .models import PaymentMonth , PaidTillJoining, MonthlyPaidAddition
from .serializers import PaymentMonthSerializer ,  PaidTillJoiningSerializer, MonthlyPaidAdditionSerializer
from profilepage.models import Profile # Make sure this import is correct for your Profile model
from rest_framework.response import Response
from rest_framework import status
# No need for ModelViewSet and viewsets imports if not used elsewhere
# from rest_framework.viewsets import ModelViewSet
# from rest_framework import viewsets


class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_staff:
            return True
        return request.method in permissions.SAFE_METHODS


class PaymentMonthListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]

    # Override get_queryset to filter by profile ID if provided in query params
    def get_queryset(self):
        queryset = PaymentMonth.objects.all()
        profile_id = self.request.query_params.get('profile')
        if profile_id:
            try:
                # Assuming 'profile' is a ForeignKey to Profile model
                profile = Profile.objects.get(id=profile_id)
                queryset = queryset.filter(profile=profile)
            except Profile.DoesNotExist:
                # Handle case where profile_id does not exist
                queryset = PaymentMonth.objects.none() # Return empty queryset if profile not found
        return queryset

    # Optional: You might want to explicitly set the profile during creation if not handled by serializer's create method
    # def perform_create(self, serializer):
    #     profile_id = self.request.data.get('profile')
    #     if profile_id:
    #         try:
    #             profile_instance = Profile.objects.get(id=profile_id)
    #             serializer.save(profile=profile_instance)
    #         except Profile.DoesNotExist:
    #             raise serializers.ValidationError({"profile": "Profile with this ID does not exist."})
    #     else:
    #         # Fallback if profile is not provided in data, might link to admin's profile or raise error
    #         # Or, if your serializer already handles this with `profile = serializers.PrimaryKeyRelatedField(...)`
    #         serializer.save()


class PaymentMonthDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


class MySalarySlipsView(generics.ListAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        profile = Profile.objects.get(user=self.request.user)
        return PaymentMonth.objects.filter(profile=profile)


class PaidTillJoiningCreateView(generics.CreateAPIView):
    queryset = PaidTillJoining.objects.all()
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAdminUser]

# 👇 Employees can view their total paid amount
class TotalPaidView(generics.RetrieveAPIView):
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile = Profile.objects.get(user=self.request.user)
        return PaidTillJoining.objects.get(profile=profile)

# 👇 2. Admin can add monthly payments
class MonthlyPaidAddView(generics.ListCreateAPIView):
    serializer_class = MonthlyPaidAdditionSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return MonthlyPaidAddition.objects.all()

# 👇 3. Employees can view their monthly payments
class EmployeeMonthlyPaymentsView(generics.ListAPIView):
    serializer_class = MonthlyPaidAdditionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        profile = Profile.objects.get(user=self.request.user)
        return MonthlyPaidAddition.objects.filter(profile=profile)

# 👇 4. Admin can set initial paid till joining amount for a profile (One-time only)
class AdminSetInitialPaidView(generics.CreateAPIView):
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        profile_id = request.data.get('profile')

        if PaidTillJoining.objects.filter(profile_id=profile_id).exists():
            return Response(
                {"profile": ["paid till joining with this profile already exists."]},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().create(request, *args, **kwargs)
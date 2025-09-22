from rest_framework import generics, permissions
from .models import PaymentMonth , PaidTillJoining, MonthlyPaidAddition
from .serializers import PaymentMonthSerializer ,  PaidTillJoiningSerializer, MonthlyPaidAdditionSerializer
from profilepage.models import Profile  
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import NotFound



class IsAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_staff:
            return True
        return request.method in permissions.SAFE_METHODS


class PaymentMonthListCreateView(generics.ListCreateAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]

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

   


class PaymentMonthDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = PaymentMonth.objects.all()
    serializer_class = PaymentMonthSerializer
    permission_classes = [IsAdminOrReadOnly]


class MySalarySlipsView(generics.ListAPIView):
    serializer_class = PaymentMonthSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            profile = Profile.objects.get(user=self.request.user)
            return PaymentMonth.objects.filter(profile=profile)
        except Profile.DoesNotExist:
            return PaymentMonth.objects.none()


class PaidTillJoiningCreateView(generics.CreateAPIView):
    queryset = PaidTillJoining.objects.all()
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAdminUser]



class TotalPaidView(generics.RetrieveAPIView):
    serializer_class = PaidTillJoiningSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        try:
            profile = Profile.objects.get(user=self.request.user)
            return PaidTillJoining.objects.get(profile=profile)
        except (Profile.DoesNotExist, PaidTillJoining.DoesNotExist):
            raise NotFound("No record found for this user.")




class MonthlyPaidAddView(generics.ListCreateAPIView):
    serializer_class = MonthlyPaidAdditionSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return MonthlyPaidAddition.objects.all()



class EmployeeMonthlyPaymentsView(generics.ListAPIView):
    serializer_class = MonthlyPaidAdditionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        profile = get_object_or_404(Profile, user=self.request.user)
        return MonthlyPaidAddition.objects.filter(profile=profile)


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
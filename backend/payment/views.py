from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.decorators import authentication_classes, permission_classes

from .models import Profile, PaymentMonth, AdvancePayment
from .serializers import PaymentMonthSerializer, AdvancePaymentSerializer


@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class PaymentMonthView(APIView):

    def get(self, request, profile_id):
        user = request.user
        try:
            profile = Profile.objects.get(pk=profile_id)
            if not user.is_staff and profile.user != user:
                return Response({'msg': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

            months = profile.payment_months.all().order_by('-created_at')
            serializer = PaymentMonthSerializer(months, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

    def post(self, request, profile_id):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can create months'}, status=status.HTTP_403_FORBIDDEN)

        try:
            profile = Profile.objects.get(pk=profile_id)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['profile'] = profile.id
        serializer = PaymentMonthSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Month created', 'data': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, profile_id):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can update salary/status'}, status=status.HTTP_403_FORBIDDEN)

        try:
            profile = Profile.objects.get(pk=profile_id)
        except Profile.DoesNotExist:
            return Response({'msg': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)

        month_name = request.data.get('month')
        try:
            payment_month = PaymentMonth.objects.get(profile=profile, month=month_name)
        except PaymentMonth.DoesNotExist:
            return Response({'msg': 'Month record not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PaymentMonthSerializer(payment_month, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'msg': 'Month updated', 'data': serializer.data}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#advances

@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class AdvancePaymentView(APIView):
    def post(self, request, month_id):
        if not request.user.is_staff:
            return Response({'msg': 'Only admin can give advance'}, status=status.HTTP_403_FORBIDDEN)

        try:
            month = PaymentMonth.objects.get(pk=month_id)
        except PaymentMonth.DoesNotExist:
            return Response({'msg': 'Month not found'}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['payment_month'] = month.id
        serializer = AdvancePaymentSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            # recalculate final_payment
            month.save()
            return Response({'msg': 'Advance added', 'data': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class UserPaymentHistoryView(APIView):
    def get(self, request):
        user = request.user

        try:
            profile = user.profile  # OneToOne relation assumed
        except:
            return Response({"msg": "Profile not found"}, status=404)

        payments = PaymentMonth.objects.filter(profile=profile).order_by('-month')
        serializer = PaymentMonthSerializer(payments, many=True)

        return Response({
            "msg": "Your payment history",
            "payments": serializer.data
        })


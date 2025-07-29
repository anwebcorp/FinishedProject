from rest_framework import serializers
from .models import PaymentMonth, AdvancePayment , PaidTillJoining, MonthlyPaidAddition
from django.utils import timezone
from rest_framework import serializers
from .models import PaymentMonth
from profilepage.models import Profile


class PaymentMonthSerializer(serializers.ModelSerializer):
    # This will allow you to pass profile's ID (e.g., 1, 2, 3) in the request
    profile = serializers.PrimaryKeyRelatedField(queryset=Profile.objects.all(), required=True)

    class Meta:
        model = PaymentMonth
        fields = '__all__' 


class AdvancePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdvancePayment
        fields = ['id', 'amount', 'note', 'given_on']


class PaymentMonthSerializer(serializers.ModelSerializer):
    advances = AdvancePaymentSerializer(many=True)
    profile_name = serializers.CharField(source='profile.name', read_only=True)

    class Meta:
        model = PaymentMonth
        fields = [
            'id', 'profile', 'profile_name', 'month', 'basic_salary',
            'leave_deduction', 'leave_deduction_message',
            'equipment_recovery', 'equipment_recovery_message',
            'loan_deduction', 'loan_deduction_message',
            'total_advance', 'net_pay', 'status',
            'advances', 'created_at'
        ]
        read_only_fields = ['total_advance', 'net_pay', 'created_at']

    def calculate_total_advance(self, advances_data):
        return sum(a['amount'] for a in advances_data)

    def calculate_net_pay(self, validated_data, total_advance):
        return (
            validated_data.get('basic_salary', 0)
            - validated_data.get('leave_deduction', 0)
            - validated_data.get('equipment_recovery', 0)
            - validated_data.get('loan_deduction', 0)
            - total_advance
        )

    def create(self, validated_data):
        advances_data = validated_data.pop('advances', [])
        payment = PaymentMonth.objects.create(**validated_data)

        for advance_data in advances_data:
            AdvancePayment.objects.create(payment_month=payment, **advance_data)  # ✅ Corrected line

        total_advance = self.calculate_total_advance(advances_data)
        payment.total_advance = total_advance
        payment.net_pay = self.calculate_net_pay(validated_data, total_advance)
        payment.save()
        return payment

    def update(self, instance, validated_data):
        advances_data = validated_data.pop('advances', [])

        # Update main PaymentMonth fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # Delete old advances and re-create
        instance.advances.all().delete()
        for advance_data in advances_data:
            AdvancePayment.objects.create(payment_month=instance, **advance_data)

        total_advance = self.calculate_total_advance(advances_data)
        instance.total_advance = total_advance
        instance.net_pay = self.calculate_net_pay(validated_data, total_advance)
        instance.save()
        return instance
    


class MonthlyPaidAdditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonthlyPaidAddition
        fields = ['id', 'month', 'amount', 'created_at']

class PaidTillJoiningSerializer(serializers.ModelSerializer):
    total_paid = serializers.SerializerMethodField()
    monthly_payments = MonthlyPaidAdditionSerializer(many=True, read_only=True)

    class Meta:
        model = PaidTillJoining
        fields = ['profile','joining_date', 'initial_amount', 'total_paid', 'monthly_payments']

    def get_total_paid(self, obj):
        return obj.initial_amount + sum(p.amount for p in obj.monthly_payments.all())
from rest_framework import serializers
from .models import PaymentMonth, Deduction, Allowance
from profilepage.models import Profile


class DeductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deduction
        fields = ['id', 'reason', 'amount']


class AllowanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Allowance
        fields = ['id', 'name', 'amount']


class PaymentMonthSerializer(serializers.ModelSerializer):
    profile_name = serializers.CharField(source='profile.name', read_only=True)
    deductions = DeductionSerializer(many=True, required=False)
    allowances = AllowanceSerializer(many=True, required=False)

    class Meta:
        model = PaymentMonth
        fields = [
            'id',
            'profile',
            'profile_name',
            'months',
            'total_months',
            'basic_salary',
            'deductions',
            'allowances',
            'total_deductions',
            'total_allowances',
            'net_pay',
            'payment_status',
            'created_at'
        ]
        read_only_fields = [
            'total_deductions',
            'total_allowances',
            'net_pay',
            'created_at'
        ]

    def create(self, validated_data):
        deductions_data = validated_data.pop('deductions', [])
        allowances_data = validated_data.pop('allowances', [])

        payment = PaymentMonth.objects.create(**validated_data)

        for d in deductions_data:
            Deduction.objects.create(payment_month=payment, **d)

        for a in allowances_data:
            Allowance.objects.create(payment_month=payment, **a)

        payment.save()
        return payment

    def update(self, instance, validated_data):
        deductions_data = validated_data.pop('deductions', None)
        allowances_data = validated_data.pop('allowances', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if deductions_data is not None:
            instance.deductions.all().delete()
            for d in deductions_data:
                Deduction.objects.create(payment_month=instance, **d)

        if allowances_data is not None:
            instance.allowances.all().delete()
            for a in allowances_data:
                Allowance.objects.create(payment_month=instance, **a)

        instance.save()
        return instance

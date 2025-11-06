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
    profile = serializers.PrimaryKeyRelatedField(queryset=Profile.objects.all(), required=True)
    profile_name = serializers.CharField(source='profile.name', read_only=True)

    deductions = DeductionSerializer(many=True, required=False)
    allowances = AllowanceSerializer(many=True, required=False)

    class Meta:
        model = PaymentMonth
        fields = [
            'id', 'profile', 'profile_name', 'month', 'basic_salary',
            'deductions', 'allowances',
            'total_deductions', 'total_allowances', 'net_pay',
            'payment_status', 'created_at'
        ]
        read_only_fields = ['total_deductions', 'total_allowances', 'net_pay', 'created_at']

    # ---------- Create ----------
    def create(self, validated_data):
        deductions_data = validated_data.pop('deductions', [])
        allowances_data = validated_data.pop('allowances', [])

        payment = PaymentMonth.objects.create(**validated_data)

        # create deductions
        for deduction in deductions_data:
            Deduction.objects.create(payment_month=payment, **deduction)

        # create allowances
        for allowance in allowances_data:
            Allowance.objects.create(payment_month=payment, **allowance)

        # update totals and net pay
        payment.total_deductions = sum(d['amount'] for d in deductions_data)
        payment.total_allowances = sum(a['amount'] for a in allowances_data)
        payment.net_pay = payment.basic_salary - payment.total_deductions + payment.total_allowances
        payment.save()

        return payment

    # ---------- Update ----------
    def update(self, instance, validated_data):
        deductions_data = validated_data.pop('deductions', None)
        allowances_data = validated_data.pop('allowances', None)

        # update normal fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        # only update deductions if provided
        if deductions_data is not None:
            instance.deductions.all().delete()
            for deduction in deductions_data:
                Deduction.objects.create(payment_month=instance, **deduction)

        # only update allowances if provided
        if allowances_data is not None:
            instance.allowances.all().delete()
            for allowance in allowances_data:
                Allowance.objects.create(payment_month=instance, **allowance)

        # update totals only if related data changed
        instance.total_deductions = sum(d.amount for d in instance.deductions.all())
        instance.total_allowances = sum(a.amount for a in instance.allowances.all())
        instance.net_pay = instance.basic_salary - instance.total_deductions + instance.total_allowances
        instance.save()

        return instance

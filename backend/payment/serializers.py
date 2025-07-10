from rest_framework import serializers
from .models import PaymentMonth , AdvancePayment

class AdvancePaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdvancePayment
        fields = ['id', 'amount', 'note', 'given_on']


class PaymentMonthSerializer(serializers.ModelSerializer):
    advances = AdvancePaymentSerializer(many=True, read_only=True)
    total_advance = serializers.SerializerMethodField()
    net_pay = serializers.SerializerMethodField()

    class Meta:
        model = PaymentMonth
        fields = ['id', 'profile', 'month', 'base_salary', 'final_payment', 'status', 'advances', 'total_advance', 'net_pay', 'created_at']

    def get_total_advance(self, obj):
        return sum(a.amount for a in obj.advances.all())

    def get_net_pay(self, obj):
        return obj.base_salary - self.get_total_advance(obj)

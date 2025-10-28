from rest_framework import serializers
from .models import Loan, LoanRepayment, LoanSummary
from profilepage.models import Profile


class LoanSerializer(serializers.ModelSerializer):
    profile_name = serializers.CharField(source='profile.name', read_only=True)

    class Meta:
        model = Loan
        fields = ['id', 'profile', 'profile_name', 'issue_date', 'reason', 'amount']


class LoanRepaymentSerializer(serializers.ModelSerializer):
    profile_name = serializers.CharField(source='profile.name', read_only=True)

    class Meta:
        model = LoanRepayment
        fields = ['id', 'profile', 'profile_name', 'repay_date', 'reason', 'amount']


class LoanSummarySerializer(serializers.ModelSerializer):
    profile_name = serializers.CharField(source='profile.name', read_only=True)
    remaining = serializers.ReadOnlyField()

    class Meta:
        model = LoanSummary
        fields = ['profile', 'profile_name', 'total_loan', 'total_repaid', 'remaining']

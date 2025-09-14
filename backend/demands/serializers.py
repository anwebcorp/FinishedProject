from rest_framework import serializers
from .models import GenerateDemand

class DemandSerializer(serializers.ModelSerializer):
    created_by_username = serializers.SerializerMethodField()
    recommended_by_username = serializers.SerializerMethodField()
    approved_by_username = serializers.SerializerMethodField()
    payment_released_by_username = serializers.SerializerMethodField()
    rejected_by_username = serializers.SerializerMethodField()

    class Meta:
        model = GenerateDemand
        fields = "__all__"
        read_only_fields = [
            "created_by",
            "created_at",
            "recommended_at",
            "approved_at",
            "payment_released_at",
            "rejected_at",
            "recommended_by",
            "approved_by",
            "payment_released_by",
            "rejected_by",
        ]

    def get_created_by_username(self, obj):
        return obj.created_by.username if obj.created_by else None

    def get_recommended_by_username(self, obj):
        return obj.recommended_by.username if obj.recommended_by else None

    def get_approved_by_username(self, obj):
        return obj.approved_by.username if obj.approved_by else None

    def get_payment_released_by_username(self, obj):
        return obj.payment_released_by.username if obj.payment_released_by else None

    def get_rejected_by_username(self, obj):
        return obj.rejected_by.username if obj.rejected_by else None

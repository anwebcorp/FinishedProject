from rest_framework import serializers
from .models import Attendance, MonthlyAttendance


class AttendanceSerializer(serializers.ModelSerializer):
    monthly = serializers.PrimaryKeyRelatedField(read_only=True)  # Add this line

    class Meta:
        model = Attendance
        fields = ["id", "date", "day", "time", "status", "location", "monthly", "profile"]
        read_only_fields = ["day", "time", "monthly"]



class MonthlyAttendanceSerializer(serializers.ModelSerializer):
    daily_records = AttendanceSerializer(many=True, read_only=True)

    class Meta:
        model = MonthlyAttendance
        fields = ["id", "year", "month", "total_present", "total_absent", "total_leave", "daily_records"]

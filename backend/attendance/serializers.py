from rest_framework import serializers
from .models import Attendance, MonthlyAttendance


class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ["id", "date", "day", "time", "status", "location", "monthly"]
        read_only_fields = ["day", "time", "monthly"]

    def validate_status(self, value):
        request = self.context.get("request")

        # Agar already Leave hai to koi bhi update na kar sake
        if self.instance and self.instance.status == "Leave":
            raise serializers.ValidationError("Leave once marked cannot be changed.")

        # Agar employee Leave mark karne ki koshish kare
        if value == "Leave" and request and not request.user.is_staff:
            raise serializers.ValidationError("Only admin can mark Leave.")
        
        return value



class MonthlyAttendanceSerializer(serializers.ModelSerializer):
    daily_records = AttendanceSerializer(many=True, read_only=True)

    class Meta:
        model = MonthlyAttendance
        fields = ["id", "year", "month", "total_present", "total_absent", "total_leave", "daily_records"]

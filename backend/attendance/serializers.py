from rest_framework import serializers
from .models import AttendanceSheet, AttendanceRecord

# --- Nested AttendanceRecord Serializer ---
class AttendanceRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceRecord
        fields = ['id', 'sheet', 'date', 'day', 'status']
        extra_kwargs = {
            'sheet': {'required': False}
        }

# --- For Creating Sheet with Nested Records ---
class AttendanceSheetCreateSerializer(serializers.ModelSerializer):
    records = AttendanceRecordSerializer(many=True)

    class Meta:
        model = AttendanceSheet
        fields = ['id', 'profile', 'month', 'year', 'records']

    def create(self, validated_data):
        records_data = validated_data.pop('records')
        sheet = AttendanceSheet.objects.create(**validated_data)

        for record_data in records_data:
            AttendanceRecord.objects.create(sheet=sheet, **record_data)

        return sheet

# --- For Viewing Sheet with Summary ---
class AttendanceSheetSerializer(serializers.ModelSerializer):
    records = AttendanceRecordSerializer(many=True, read_only=True)
    summary = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceSheet
        fields = ['id', 'profile', 'month', 'year', 'records', 'summary']

    def get_summary(self, obj):
        present = obj.records.filter(status='Present').count()
        absent = obj.records.filter(status='Absent').count()
        leave = obj.records.filter(status='Leave').count()
        return {
            'total_present': present,
            'total_absent': absent,
            'total_leave': leave
        }

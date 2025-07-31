# backend/api/serializers.py

from rest_framework import serializers
from .models import MonthlyAttendanceSheet, DailyAttendanceEntry

# 🔹 Serializer for Daily Entries
class DailyAttendanceEntrySerializer(serializers.ModelSerializer):
    day = serializers.CharField(read_only=True)

    class Meta:
        model = DailyAttendanceEntry
        fields = ['id', 'date', 'day', 'status']


# 🔹 Serializer for Monthly Sheet
class MonthlyAttendanceSheetSerializer(serializers.ModelSerializer):
    profile_name = serializers.CharField(source='profile.name', read_only=True)
    entries = DailyAttendanceEntrySerializer(many=True)
    summary = serializers.SerializerMethodField()

    class Meta:
        model = MonthlyAttendanceSheet
        fields = ['id', 'profile', 'profile_name', 'month', 'year', 'status', 'entries', 'summary']
        # ADD 'profile' to read_only_fields here
        read_only_fields = ['profile_name', 'summary', 'profile']

    def create(self, validated_data):
        entries_data = validated_data.pop('entries')
        sheet = MonthlyAttendanceSheet.objects.create(**validated_data)
        for entry_data in entries_data:
            DailyAttendanceEntry.objects.create(sheet=sheet, **entry_data)
        return sheet

    def update(self, instance, validated_data):
        entries_data = validated_data.pop('entries', None)
        # No need to explicitly handle 'profile' here if it's read_only
        instance.month = validated_data.get('month', instance.month)
        instance.year = validated_data.get('year', instance.year)
        instance.status = validated_data.get('status', instance.status)
        instance.save()

        if entries_data:
            # Delete old entries and re-add new
            instance.entries.all().delete()
            for entry_data in entries_data:
                DailyAttendanceEntry.objects.create(sheet=instance, **entry_data)

        return instance

    def get_summary(self, obj):
        present = obj.entries.filter(status='Present').count()
        absent = obj.entries.filter(status='Absent').count()
        leave = obj.entries.filter(status='Leave').count()
        return {
            'present': present,
            'absent': absent,
            'leave': leave,
        }
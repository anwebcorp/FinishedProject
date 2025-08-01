# attendance/serializers.py (or wherever your serializers.py is located)
from rest_framework import serializers
from .models import MonthlyAttendanceSheet, DailyAttendanceEntry, Profile # ADD Profile here if it's your employee model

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

    # ⭐ NEW/UPDATED: Explicitly define profile as PrimaryKeyRelatedField
    # This ensures the integer ID sent from the frontend is correctly
    # used to find the corresponding Profile object.
    profile = serializers.PrimaryKeyRelatedField(queryset=Profile.objects.all()) # Make sure Profile.objects.all() is correct for your setup

    class Meta:
        model = MonthlyAttendanceSheet
        fields = ['id', 'profile', 'profile_name', 'month', 'year', 'status', 'entries', 'summary']
        # Ensure 'profile' is NOT in read_only_fields if you want to set it on create/update
        read_only_fields = ['profile_name', 'summary']

    def create(self, validated_data):
        entries_data = validated_data.pop('entries')
        # validated_data now correctly contains the Profile instance for 'profile'
        sheet = MonthlyAttendanceSheet.objects.create(**validated_data)
        for entry_data in entries_data:
            DailyAttendanceEntry.objects.create(sheet=sheet, **entry_data)
        return sheet

    def update(self, instance, validated_data):
        entries_data = validated_data.pop('entries', None)

        # ⭐ NEW/UPDATED: Handle update of profile if it's provided in validated_data
        if 'profile' in validated_data:
            instance.profile = validated_data.get('profile', instance.profile)

        instance.month = validated_data.get('month', instance.month)
        instance.year = validated_data.get('year', instance.year)
        instance.status = validated_data.get('status', instance.status)
        instance.save()

        if entries_data is not None: # Use is not None to allow empty list if sent
            # Delete old entries and re-add new
            instance.entries.all().delete()
            for entry_data in entries_data:
                DailyAttendanceEntry.objects.create(sheet=instance, **entry_data)

        return instance

    def get_summary(self, obj):
        present = obj.entries.filter(status='Present').count()
        absent = obj.entries.filter(status='Absent').count()
        leave = obj.entries.filter(status='Leave').count()
        return {'present': present, 'absent': absent, 'leave': leave}
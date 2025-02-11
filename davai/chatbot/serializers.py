from rest_framework import serializers

class MedicineSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField()
    dosage = serializers.CharField()
    side_effects = serializers.CharField()

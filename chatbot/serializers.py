from rest_framework import serializers

from .models import Medicine


class MedicineSerializer(serializers.ModelSerializer):
    aliases = serializers.ListField(source="alias_list", read_only=True)

    class Meta:
        model = Medicine
        fields = ("name", "slug", "aliases", "drug_class", "prescription", "uses", "adult_dose", "side_effects", "warnings")


class ChatSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=500, allow_blank=False, trim_whitespace=True)
    context = serializers.SlugField(required=False, allow_blank=True)

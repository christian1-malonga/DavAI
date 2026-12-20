from django.contrib import admin

from .models import Interaction, Medicine


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ("name", "drug_class", "prescription")
    list_filter = ("prescription",)
    search_fields = ("name", "aliases", "uses")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ("first", "second", "level")
    list_filter = ("level",)

from django.contrib import admin
from .models import Campaign, Character


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ('name', 'campaign', 'user', 'character_class', 'level', 'created_at')
    list_filter = ('campaign', 'character_class', 'level')
    search_fields = ('name', 'user__username', 'campaign__name')
    readonly_fields = ('created_at', 'updated_at')

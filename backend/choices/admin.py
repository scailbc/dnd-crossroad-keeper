from django.contrib import admin
from .models import Choice


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ['id', 'campaign', 'user', 'character', 'text_preview', 'created_at']
    list_filter = ['campaign', 'created_at']
    search_fields = ['text', 'user__username', 'character__name']
    readonly_fields = ['character_context', 'dm_response', 'rules_validation', 'narrative_output', 'created_at', 'updated_at']
    
    def text_preview(self, obj):
        return obj.text[:50]
    text_preview.short_description = 'Choice'

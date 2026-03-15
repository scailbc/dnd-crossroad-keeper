from rest_framework import serializers
from .models import Choice


class ChoiceSerializer(serializers.ModelSerializer):
    """Serializer for Choice model with all agent response fields."""
    
    username = serializers.CharField(source='user.username', read_only=True)
    character_name = serializers.CharField(source='character.name', read_only=True)
    
    class Meta:
        model = Choice
        fields = [
            'id',
            'campaign',
            'user',
            'username',
            'character',
            'character_name',
            'text',
            'character_context',
            'dm_response',
            'rules_validation',
            'narrative_output',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'character_context',
            'dm_response',
            'rules_validation',
            'narrative_output',
            'created_at',
            'updated_at',
        ]

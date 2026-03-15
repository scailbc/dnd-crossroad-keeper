from rest_framework import serializers
from .models import Campaign, Character


class CampaignSerializer(serializers.ModelSerializer):
    """
    Serializer for Campaign model.
    """
    class Meta:
        model = Campaign
        fields = ['id', 'name', 'description', 'created_at', 'updated_at', 'is_active']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CharacterSerializer(serializers.ModelSerializer):
    """
    Serializer for Character model.
    """
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Character
        fields = ['id', 'campaign', 'user', 'username', 'name', 'race', 'character_class', 
                  'level', 'background', 'stats', 'created_at', 'updated_at']
        read_only_fields = ['id', 'username', 'created_at', 'updated_at']

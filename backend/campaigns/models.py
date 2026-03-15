from django.db import models
from django.contrib.auth.models import User


class Campaign(models.Model):
    """
    Model representing a D&D campaign.
    """
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'campaigns'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class Character(models.Model):
    """
    Model representing a player's character in a campaign.
    """
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='characters')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='characters')
    name = models.CharField(max_length=200)
    race = models.CharField(max_length=100, blank=True)
    character_class = models.CharField(max_length=100, blank=True)
    level = models.IntegerField(default=1)
    background = models.TextField(blank=True, help_text="Character background and personality")
    stats = models.JSONField(default=dict, blank=True, help_text="Character stats, abilities, etc.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'characters'
        ordering = ['name']
        unique_together = ['campaign', 'user']
    
    def __str__(self):
        return f"{self.name} ({self.user.username})"

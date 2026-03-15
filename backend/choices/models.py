from django.db import models
from django.contrib.auth.models import User
from campaigns.models import Campaign, Character


class Choice(models.Model):
    """
    Model representing a player's choice in a campaign.
    Processes actions through multi-agent LLM system.
    """
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='choices')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='choices', null=True, blank=True)
    character = models.ForeignKey(Character, on_delete=models.SET_NULL, related_name='choices', null=True, blank=True)
    text = models.TextField(help_text="Player's action/choice")
    
    # Agent responses
    character_context = models.TextField(blank=True, help_text="Character agent context")
    dm_response = models.TextField(blank=True, help_text="DM agent decision")
    rules_validation = models.TextField(blank=True, help_text="Rules agent validation")
    narrative_output = models.TextField(blank=True, help_text="Final narrative response")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'choices'
        ordering = ['-created_at']
    
    def __str__(self):
        user_name = self.user.username if self.user else 'Anonymous'
        return f"{user_name} - {self.text[:50]}"

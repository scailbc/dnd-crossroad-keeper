from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from campaigns.models import Campaign, Character
from .models import Choice
from .serializers import ChoiceSerializer
from agents import MultiAgentOrchestrator
from agents.config import AgentConfig
import os


class ChoiceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Choice model nested under Campaign:
    - list: GET /api/campaigns/{campaign_pk}/choices/
    - retrieve: GET /api/campaigns/{campaign_pk}/choices/{id}/
    - create: POST /api/campaigns/{campaign_pk}/choices/
    - update: PUT /api/campaigns/{campaign_pk}/choices/{id}/
    - partial_update: PATCH /api/campaigns/{campaign_pk}/choices/{id}/
    - destroy: DELETE /api/campaigns/{campaign_pk}/choices/{id}/
    
    POST accepts:
    - text: Text of the choice (required)
    - user_id: ID of the user (optional, overrides authenticated user)
    - language: Output language (default: 'en')
    - style: Narrative style (default: 'epic')
    
    Campaign ID is taken from the URL.
    
    When a choice is created, it triggers the multi-agent LLM system:
    1. Character Agent - enriches with character context
    2. DM Agent - decides what happens (consulting Rules Agent)
    3. Narrator Agent - generates final narrative response
    
    User priority:
    1. Explicit user_id in POST data
    2. Authenticated user from token/session
    3. Anonymous (null user)
    """
    serializer_class = ChoiceSerializer
    permission_classes = [AllowAny]  # Allow both authenticated and anonymous users
    
    def get_queryset(self):
        """Get choices for the specific campaign from URL"""
        campaign_pk = self.kwargs.get('campaign_pk')
        return Choice.objects.select_related('user', 'character', 'campaign').filter(campaign_id=campaign_pk)
    
    def get_campaign(self):
        """Get the campaign object from URL parameter"""
        campaign_pk = self.kwargs.get('campaign_pk')
        return get_object_or_404(Campaign, pk=campaign_pk)
    
    def create(self, request, *args, **kwargs):
        """
        Create a new choice for the campaign specified in URL.
        Campaign ID is automatically set from URL.
        Triggers multi-agent LLM processing.
        """
        # Get campaign
        campaign = self.get_campaign()
        
        # Add campaign_id from URL to request data
        data = request.data.copy()
        data['campaign'] = campaign.id
        
        # Determine user (priority: explicit user_id > authenticated > anonymous)
        user = None
        user_id = data.get('user_id')
        if user_id is not None:
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return Response(
                    {'user_id': 'User not found'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        elif request.user.is_authenticated:
            user = request.user
        
        # Get character for this user in this campaign (if exists)
        character = None
        character_dict = None
        if user:
            try:
                character = Character.objects.get(campaign=campaign, user=user)
                character_dict = {
                    'name': character.name,
                    'race': character.race,
                    'character_class': character.character_class,
                    'level': character.level,
                    'background': character.background,
                    'stats': character.stats,
                }
            except Character.DoesNotExist:
                pass
        
        # Get narrative preferences from request
        language = data.get('language', 'en')
        style = data.get('style', 'epic')
        
        # Create choice instance (without agent responses yet)
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        
        choice = Choice(
            campaign=campaign,
            user=user,
            character=character,
            text=data['text']
        )
        
        # Process through multi-agent system if API key is configured
        config = AgentConfig()
        if config.is_enabled():
            try:
                self._log_info("Processing choice through multi-agent system...")
                
                # Get campaign history (last 10 choices)
                campaign_history = list(
                    Choice.objects
                    .filter(campaign=campaign)
                    .order_by('-created_at')[:10]
                    .values_list('narrative_output', flat=True)
                )
                campaign_history.reverse()  # Chronological order
                
                # Prepare campaign dict
                campaign_dict = {
                    'name': campaign.name,
                    'description': campaign.description,
                }
                
                # Process through agents
                orchestrator = MultiAgentOrchestrator(config)
                agent_results = orchestrator.process_choice(
                    action=choice.text,
                    character=character_dict,
                    campaign=campaign_dict,
                    campaign_history=campaign_history,
                    language=language,
                    style=style
                )
                
                # Store agent responses
                choice.character_context = agent_results['character_context']
                choice.dm_response = agent_results['dm_response']
                choice.rules_validation = agent_results['rules_validation']
                choice.narrative_output = agent_results['narrative_output']
                
                self._log_info("Multi-agent processing complete")
                
            except Exception as e:
                self._log_error(f"Multi-agent processing failed: {e}")
                choice.narrative_output = f"Error processing choice: {str(e)}"
        else:
            self._log_info("Multi-agent system disabled (no API key configured)")
            choice.narrative_output = "Multi-agent processing disabled (no API key configured)"
        
        # Save choice with all responses
        choice.save()
        
        # Return serialized response
        serializer = self.get_serializer(choice)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def list(self, request, *args, **kwargs):
        """List all choices for the campaign"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """Get a single choice"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    @staticmethod
    def _log_info(message: str):
        """Log info message."""
        print(f"[API] {message}")
    
    @staticmethod
    def _log_error(message: str):
        """Log error message."""
        print(f"[ERROR] {message}")

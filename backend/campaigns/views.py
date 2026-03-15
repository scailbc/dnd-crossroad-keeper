from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Campaign, Character
from .serializers import CampaignSerializer, CharacterSerializer


class CampaignViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Campaign model providing:
    - list: GET /api/campaigns/
    - retrieve: GET /api/campaigns/{id}/
    - create: POST /api/campaigns/
    - update: PUT /api/campaigns/{id}/
    - partial_update: PATCH /api/campaigns/{id}/
    - destroy: DELETE /api/campaigns/{id}/
    """
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer
    
    def list(self, request, *args, **kwargs):
        """List all campaigns"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """Get a single campaign by ID"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """Create a new campaign"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def update(self, request, *args, **kwargs):
        """Update a campaign (full update)"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    def partial_update(self, request, *args, **kwargs):
        """Update a campaign (partial update)"""
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)


class CharacterViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Character model:
    - list: GET /api/characters/
    - retrieve: GET /api/characters/{id}/
    - create: POST /api/characters/
    - update: PUT /api/characters/{id}/
    - partial_update: PATCH /api/characters/{id}/
    - destroy: DELETE /api/characters/{id}/
    """
    queryset = Character.objects.select_related('campaign', 'user').all()
    serializer_class = CharacterSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """Filter by campaign or user if provided"""
        queryset = Character.objects.select_related('campaign', 'user').all()
        campaign_id = self.request.query_params.get('campaign_id')
        user_id = self.request.query_params.get('user_id')
        
        if campaign_id:
            queryset = queryset.filter(campaign_id=campaign_id)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        return queryset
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
        
        # Save the choice
        choice.save()
        
        # Return serialized response
        response_serializer = self.get_serializer(choice)
        headers = self.get_success_headers(response_serializer.data)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def list(self, request, *args, **kwargs):
        """List all choices for this campaign"""
        # Verify campaign exists
        self.get_campaign()
        queryset = self.filter_queryset(self.get_queryset())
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

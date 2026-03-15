"""
Multi-Agent Orchestrator: Coordinates all agents in the workflow.
"""
from typing import Optional, Dict, List
from .config import OpenRouterClient, AgentConfig
from .character_agent import CharacterAgent
from .dm_agent import DMAgent
from .rules_agent import RulesAgent
from .narrator_agent import NarratorAgent


class MultiAgentOrchestrator:
    """
    Orchestrates the multi-agent workflow for processing player choices.
    
    Coordinates the flow between Character, DM, Rules, and Narrator agents.
    """
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the orchestrator with all agents.
        
        Args:
            config: Optional agent configuration
        """
        self.config = config or AgentConfig()
        self.client = OpenRouterClient(self.config)
        
        # Initialize agents
        self.rules_agent = RulesAgent(self.client, self.config)
        self.character_agent = CharacterAgent(self.client, self.config)
        self.dm_agent = DMAgent(self.client, self.config, self.rules_agent)
        self.narrator_agent = NarratorAgent(self.client, self.config)
        
        self._log("Multi-agent orchestrator initialized")
    
    def process_choice(self, 
                      action: str,
                      character: Optional[Dict],
                      campaign: Dict,
                      campaign_history: List[str],
                      language: str = 'en',
                      style: str = 'epic') -> Dict[str, str]:
        """
        Process a player choice through all agents.
        
        Args:
            action: Player's action text
            character: Character info dict
            campaign: Campaign info dict
            campaign_history: List of recent events
            language: Output language ('en', 'it', 'es', 'fr')
            style: Narrative style ('epic', 'casual', 'dramatic', 'humorous')
        
        Returns:
            Dict with all agent outputs:
            - character_context: Enriched action
            - dm_response: DM decision
            - rules_validation: Rules validation
            - narrative_output: Final narrative
        """
        self._log(f"Processing choice: {action[:50]}...")
        
        # Agent 1: Enrich with character context
        character_context = self.character_agent.process(action, character, campaign)
        
        # Agent 2: DM decides (consulting Agent 3: Rules)
        dm_result = self.dm_agent.decide(character_context, character, campaign, campaign_history)
        
        # Agent 4: Generate final narrative
        narrative_output = self.narrator_agent.narrate(
            dm_result['decision'],
            dm_result['rules_validation'],
            language=language,
            style=style
        )
        
        self._log("Processing complete")
        
        return {
            'character_context': character_context,
            'dm_response': dm_result['decision'],
            'rules_validation': dm_result['rules_validation'],
            'narrative_output': narrative_output,
        }
    
    def _log(self, message: str):
        """Log a message from the orchestrator."""
        print(f"[Orchestrator] {message}")

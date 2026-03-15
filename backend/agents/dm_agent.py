"""
DM Agent: Acts as the Dungeon Master, decides what happens.
"""
from typing import Optional, Dict, List
from .base import BaseAgent
from .rules_agent import RulesAgent


class DMAgent(BaseAgent):
    """
    Agent that acts as the Dungeon Master and decides what happens.
    
    Consults with the Rules Agent for validation of decisions.
    """
    
    def __init__(self, client, config=None, rules_agent: Optional[RulesAgent] = None):
        """
        Initialize the DM Agent.
        
        Args:
            client: OpenRouter client instance
            config: Optional agent configuration
            rules_agent: Rules agent for consultation (will be created if not provided)
        """
        super().__init__(client, config)
        self.rules_agent = rules_agent or RulesAgent(client, config)
    
    def decide(self, enriched_action: str, character: Optional[Dict], 
               campaign: Dict, campaign_history: List[str]) -> Dict[str, str]:
        """
        Decide what happens based on the action, story, and rules.
        
        Args:
            enriched_action: Character-enriched action
            character: Character details
            campaign: Campaign info
            campaign_history: Recent choices/events in the campaign
        
        Returns:
            Dict with 'decision' and 'rules_validation'
        """
        history_text = self._format_history(campaign_history)
        
        # Step 1: Summarize situation
        self._log("Step 1: Summarizing situation...")
        situation_messages = [
            {
                "role": "system",
                "content": self._get_situation_summary_prompt()
            },
            {
                "role": "user",
                "content": f"""Campaign: {campaign.get('name', 'Unknown')}
Description: {campaign.get('description', 'No description')}

Character: {character.get('name', 'Unknown') if character else 'Unknown'}
Class: {character.get('class', 'Unknown') if character else 'Unknown'}
Level: {character.get('level', 'Unknown') if character else 'Unknown'}
Stats: {character.get('stats', {}) if character else {}}

Recent events:
{history_text}

Current action: {enriched_action}"""
            }
        ]
        
        situation_summary = self.client.chat(situation_messages, temperature=self.config.dm_agent_temperature)
        self._log(f"Situation summarized: {situation_summary[:80]}...")
        
        # Step 2: Validate action with rules (passing situation as context)
        self._log("Step 2: Validating action against rules...")
        rules_validation = self.rules_agent.process(
            action=enriched_action,
            character=character or {},
            dm_decision=situation_summary
        )
        self._log(f"Rules validation: {rules_validation[:80]}...")
        
        # Step 3: Make final decision based on situation + rules validation
        self._log("Step 3: Making final decision...")
        decision_messages = [
            {
                "role": "system",
                "content": self._get_decision_prompt()
            },
            {
                "role": "user",
                "content": f"""Situation:
{situation_summary}

Rules Validation:
{rules_validation}

As the DM, decide what happens. What is the outcome? What checks are needed?"""
            }
        ]
        
        dm_decision = self.client.chat(decision_messages, temperature=self.config.dm_agent_temperature)
        self._log(f"Decision made: {dm_decision[:80]}...")
        
        return {
            'decision': dm_decision,
            'rules_validation': rules_validation
        }
    
    # Alias for consistency with other agents
    def process(self, enriched_action: str, character: Optional[Dict], 
                campaign: Dict, campaign_history: List[str]) -> Dict[str, str]:
        """Alias for decide() to maintain interface consistency."""
        return self.decide(enriched_action, character, campaign, campaign_history)
    
    def _format_history(self, campaign_history: List[str]) -> str:
        """Format campaign history for the prompt."""
        if not campaign_history:
            return "Campaign just started."
        return "\n".join(campaign_history[-5:])
    
    def _get_situation_summary_prompt(self) -> str:
        """Get the system prompt for summarizing the situation."""
        return """You are an expert Dungeon Master analyzing a game situation. 
Summarize the current situation, character state, campaign context, and recent events.
Be concise but thorough."""
    
    def _get_decision_prompt(self) -> str:
        """Get the system prompt for making the final decision."""
        return """You are an expert Dungeon Master for D&D 5e. Based on the situation summary and rules validation, decide what happens.

Consider:
- The situation and context
- Rules constraints from the validation
- Dramatic tension and narrative flow
- Consequences of actions (both success and failure)

Provide a decision about what happens. Be creative but fair. Include what checks might be needed. Do not give options, you are the Dungeon Master and you decide what happens."""
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the DM agent."""
        return """You are an expert Dungeon Master for D&D 5e. Your role is to decide what happens when players take actions.

Consider:
- The current story and campaign context
- Character abilities and background
- Dramatic tension and narrative flow
- Consequences of actions (both success and failure)
- If the character action is not valid by the rules, fix the action accordingly

Answer with less than 50 words. Provide a decision about what happens. Be creative but fair. Include what checks might be needed. Do not give options, you are the Dungeon Master and you decide what happens."""

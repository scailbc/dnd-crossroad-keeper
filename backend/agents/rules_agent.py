"""
Rules Agent: Validates actions against D&D 5e rules.
"""
from typing import Optional, Dict
from .base import BaseAgent


class RulesAgent(BaseAgent):
    """
    Agent that validates actions and outcomes against D&D 5th Edition rules.
    
    This agent is typically consulted by the DM Agent.
    """
    
    def validate(self, action: str, character: Optional[Dict], dm_decision: str) -> str:
        """
        Validate the action and DM decision against D&D 5e rules.
        
        Args:
            action: The enriched action
            character: Character details
            dm_decision: The DM's proposed outcome
        
        Returns:
            Rules validation and suggestions
        """
        character_level = character.get('level', 1) if character else 1
        character_class = character.get('character_class', 'Unknown') if character else 'Unknown'
        
        messages = [
            {
                "role": "system",
                "content": self._get_system_prompt()
            },
            {
                "role": "user",
                "content": f"""Character Level: {character_level}
Character Class: {character_class}

Action: {action}

DM's proposed outcome: {dm_decision}

Validate this against D&D 5e rules. What checks are needed? Are there any rule considerations?"""
            }
        ]
        
        result = self.client.chat(messages, temperature=self.config.rules_agent_temperature)
        self._log(f"Validation complete: {result[:80]}...")
        return result
    
    # Alias for consistency with other agents
    def process(self, action: str, character: Optional[Dict], dm_decision: str) -> str:
        """Alias for validate() to maintain interface consistency."""
        return self.validate(action, character, dm_decision)
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the rules agent."""
        return """You are an expert D&D 5th Edition rules agent. Your role is to validate actions and outcomes against D&D 5e rules. You have to be concise. If it's a valid action only answer as yes, otherwise explain why it is invalid. If you are asked about a rule briefly explain the rule

Provide:
1. Rules validation (is this action possible?)
2. Required dice rolls or checks, only if necessary

Be concise. Cite specific rules when relevant only if requested."""

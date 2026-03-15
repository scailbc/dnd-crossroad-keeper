"""
Character Agent: Enriches player actions with character-specific context.
"""
from typing import Optional, Dict
from .base import BaseAgent


class CharacterAgent(BaseAgent):
    """
    Agent that enriches player actions with character-specific information.
    
    Adds character personality, abilities, and backstory context to raw actions.
    """
    
    def process(self, action: str, character: Optional[Dict], campaign: Dict) -> str:
        """
        Enrich action with character context.
        
        Args:
            action: Player's raw action text
            character: Character info (name, class, stats, background)
            campaign: Campaign context
        
        Returns:
            Enriched action with character context
        """
        if not character:
            self._log("No character provided, returning action as-is")
            return f"Anonymous action: {action}"
        
        character_info = self._format_character_info(character)
        
        messages = [
            {
                "role": "system",
                "content": self._get_system_prompt()
            },
            {
                "role": "user",
                "content": f"""{character_info}

Campaign: {campaign.get('name', 'Unknown')}

Player's action: {action}

Provide an enriched version of this action considering the character's traits and background."""
            }
        ]
        
        result = self.client.chat(messages, temperature=self.config.character_agent_temperature)
        self._log(f"Enriched action: {result[:80]}...")
        return result
    
    def _format_character_info(self, character: Dict) -> str:
        """Format character information for the prompt."""
        return f"""Character: {character.get('name', 'Unknown')}
Race: {character.get('race', 'Unknown')}
Class: {character.get('character_class', 'Unknown')}
Level: {character.get('level', 1)}
Background: {character.get('background', 'No background provided')}"""
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the character agent."""
        return """You are a D&D character context agent. Your role is to enrich player actions with character-specific context and personality.

Given a character's details and their action, provide a brief enriched version that includes relevant character traits, abilities, or backstory that would influence how they perform this action.

Keep it concise (2-3 sentences max)."""

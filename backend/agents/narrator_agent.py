"""
Narrator Agent: Generates the final narrative response.
"""
from .base import BaseAgent


class NarratorAgent(BaseAgent):
    """
    Agent that generates the final narrative response.
    
    Controls language output and beautifies according to style configuration.
    """
    
    # Supported languages
    LANGUAGES = {
        'en': 'English',
        'it': 'Italian',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
    }
    
    # Narrative styles
    STYLES = {
        'epic': 'Write in an epic, dramatic fantasy style worthy of great fantasy novels.',
        'casual': 'Write in a casual, friendly style that feels like storytelling with friends.',
        'dramatic': 'Write in a dramatic, suspenseful style that builds tension.',
        'humorous': 'Write in a humorous, light-hearted style with witty observations.',
    }
    
    def narrate(self, dm_decision: str, rules_validation: str, 
                language: str = 'en', style: str = 'epic') -> str:
        """
        Generate final narrative output.
        
        Args:
            dm_decision: DM's decision
            rules_validation: Rules validation
            language: Output language code ('en', 'it', etc.)
            style: Narrative style ('epic', 'casual', 'dramatic', 'humorous')
        
        Returns:
            Final beautified narrative
        """
        language_name = self.LANGUAGES.get(language, 'English')
        style_instruction = self.STYLES.get(style, self.STYLES['epic'])
        
        messages = [
            {
                "role": "system",
                "content": self._get_system_prompt(language_name, style_instruction)
            },
            {
                "role": "user",
                "content": f"""DM Decision:
{dm_decision}

Rules Information:
{rules_validation}

Create the final narrative response in {language_name}."""
            }
        ]
        
        result = self.client.chat(messages, temperature=self.config.narrator_agent_temperature)
        self._log(f"Narrative generated in {language_name} ({style} style)")
        return result
    
    # Alias for consistency with other agents
    def process(self, dm_decision: str, rules_validation: str, 
                language: str = 'en', style: str = 'epic') -> str:
        """Alias for narrate() to maintain interface consistency."""
        return self.narrate(dm_decision, rules_validation, language, style)
    
    def _get_system_prompt(self, language_name: str, style_instruction: str) -> str:
        """Get the system prompt for the narrator agent."""
        return f"""You are a master storyteller and narrator for D&D campaigns. Your role is to take game decisions and present them as engaging narrative.

Style: {style_instruction}
Language: Write EVERYTHING in {language_name}.

Transform the DM's decision into beautiful narrative prose. Include:
- Vivid descriptions
- Sensory details
- Emotional impact
- Clear outcome

If dice rolls are needed, describe them narratively. Keep it concise but impactful (3-5 paragraphs max)."""

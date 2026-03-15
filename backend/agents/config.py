"""
Configuration for the multi-agent system.
"""
import os
from typing import Optional
from openai import OpenAI


class AgentConfig:
    """Configuration for agents using OpenRouter API."""
    
    def __init__(self):
        self.api_key = os.environ.get('OPENROUTER_API_KEY', '')
        self.model = os.environ.get('OPENROUTER_MODEL', 'openai/gpt-4o-mini')
        self.base_url = "https://openrouter.ai/api/v1"
        
        # Agent-specific settings
        self.character_agent_temperature = float(os.environ.get('CHARACTER_AGENT_TEMP', '0.7'))
        self.dm_agent_temperature = float(os.environ.get('DM_AGENT_TEMP', '0.8'))
        self.rules_agent_temperature = float(os.environ.get('RULES_AGENT_TEMP', '0.3'))
        self.narrator_agent_temperature = float(os.environ.get('NARRATOR_AGENT_TEMP', '0.9'))
        
    def is_enabled(self) -> bool:
        """Check if the multi-agent system is enabled (API key is set)."""
        return bool(self.api_key)
    
    def validate(self) -> tuple[bool, Optional[str]]:
        """
        Validate configuration.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.api_key:
            return False, "OPENROUTER_API_KEY is not set"
        
        if not self.model:
            return False, "OPENROUTER_MODEL is not set"
        
        return True, None


class OpenRouterClient:
    """Client for OpenRouter API using OpenAI SDK."""
    
    def __init__(self, config: Optional[AgentConfig] = None):
        self.config = config or AgentConfig()
        
        if not self.config.api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable is not set")
        
        self.client = OpenAI(
            base_url=self.config.base_url,
            api_key=self.config.api_key,
        )
    
    def chat(self, messages: list[dict[str, str]], temperature: float = 0.7) -> str:
        """
        Send chat completion request to OpenRouter.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-1)
        
        Returns:
            Generated text response
        
        Raises:
            Exception: If API call fails
        """
        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"[ERROR] OpenRouter API call failed: {e}")
            raise

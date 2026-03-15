"""
Base classes for agents.
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional, List
from .config import OpenRouterClient, AgentConfig


class BaseAgent(ABC):
    """
    Abstract base class for all agents.
    
    All agents should inherit from this class and implement the process method.
    """
    
    def __init__(self, client: OpenRouterClient, config: Optional[AgentConfig] = None):
        """
        Initialize the agent.
        
        Args:
            client: OpenRouter client instance
            config: Optional agent configuration
        """
        self.client = client
        self.config = config or AgentConfig()
    
    @abstractmethod
    def process(self, *args, **kwargs) -> str:
        """
        Process input and generate output.
        
        This method must be implemented by all agent subclasses.
        """
        pass
    
    def _log(self, message: str):
        """Log a message with the agent's name."""
        agent_name = self.__class__.__name__
        print(f"[{agent_name}] {message}")

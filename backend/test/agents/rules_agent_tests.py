#!/usr/bin/env python
import os
import sys
import django

backend_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, backend_path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from agents import RulesAgent
from agents.config import AgentConfig, OpenRouterClient


class RulesAgentTest:
    def __init__(self):
        config = AgentConfig()
        if not config.is_enabled():
            raise RuntimeError("OPENROUTER_API_KEY not set in environment variables")
        client = OpenRouterClient(config)
        self.rules_agent = RulesAgent(client, config)
    
    def test_stunned_condition(self):
        print("\n" + "=" * 70)
        print("TEST 1: Cosa succede ad un personaggio stordito?")
        print("=" * 70)
        try:
            response = self.rules_agent.process(
                action="Cosa succede ad un personaggio in stato stordito in D&D 5e?",
                character={'name': 'Test', 'class': 'Fighter'},
                dm_decision=""
            )
            print(response)
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    def test_multiple_spells(self):
        print("\n" + "=" * 70)
        print("TEST 2: Posso usare 2 magie in un turno?")
        print("=" * 70)
        try:
            response = self.rules_agent.process(
                action="In D&D 5e, posso lanciare 2 azioni di magia nello stesso turno?",
                character={'name': 'Test', 'class': 'Wizard'},
                dm_decision=""
            )
            print(response)
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    def run_all(self):
        self.test_stunned_condition()
        self.test_multiple_spells()


if __name__ == '__main__':
    try:
        test = RulesAgentTest()
        test.run_all()
    except RuntimeError as e:
        print(f"FATAL ERROR: {e}")
        exit(1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        exit(0)

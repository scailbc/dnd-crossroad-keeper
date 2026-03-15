#!/usr/bin/env python
import os
import sys
import django

backend_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, backend_path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from agents import DMAgent
from agents.config import AgentConfig, OpenRouterClient


class DMAgentTest:
    def __init__(self):
        config = AgentConfig()
        if not config.is_enabled():
            raise RuntimeError("OPENROUTER_API_KEY not set in environment variables")
        client = OpenRouterClient(config)
        self.dm_agent = DMAgent(client, config)
    
    def test_stunned_character_help(self):
        print("\n" + "=" * 70)
        print("TEST 1: Personaggio stordito grida aiuto")
        print("=" * 70)
        try:
            response = self.dm_agent.process(
                enriched_action="Thorin grida disperatamente: 'Aiutatemi sono in fin di vita!'",
                character={
                    'name': 'Thorin Ironfist',
                    'class': 'Barbarian',
                    'level': 5,
                    'condition': 'stunned'
                },
                campaign={
                    'name': 'Lost Mines of Phandelver',
                    'description': 'Un classico avventura D&D'
                },
                campaign_history=[
                    "I giocatori entrano nel dungeon del mago rosso",
                    "Thorin carica il mago",
                    "Il pago usa Power Word Stun e stordisce Thorin"
                ]
            )
            print(f"\nDM Decision:")
            print("-" * 70)
            print(response.get('decision', 'N/A'))
            print(f"\nRules Validation:")
            print("-" * 70)
            print(response.get('rules_validation', 'N/A'))
        except Exception as e:
            print(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
    
    def run_all(self):
        self.test_stunned_character_help()


if __name__ == '__main__':
    try:
        test = DMAgentTest()
        test.run_all()
    except RuntimeError as e:
        print(f"FATAL ERROR: {e}")
        exit(1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        exit(0)

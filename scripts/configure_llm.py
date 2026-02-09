"""Script to configure LLM provider."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm.selector import LLMSelector


def main():
    """Main function for LLM configuration."""
    selector = LLMSelector()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "test":
            selector.test_connection()
        elif command == "list":
            print("\nAvailable providers:")
            for provider in selector.list_providers():
                print(f"  - {provider}")
        elif command == "show":
            config = selector.config
            if config:
                print("\nCurrent configuration:")
                print(f"  Provider: {config.get('provider', 'Not set')}")
                print(f"  Model: {config.get('model', 'Not set')}")
                api_key = config.get('api_key', '')
                if api_key:
                    masked = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
                    print(f"  API Key: {masked}")
                else:
                    print(f"  API Key: Not set")
            else:
                print("No configuration found. Run 'configure' to set up.")
        else:
            print(f"Unknown command: {command}")
            print("\nUsage:")
            print("  python3 scripts/configure_llm.py          # Interactive configuration")
            print("  python3 scripts/configure_llm.py test      # Test connection")
            print("  python3 scripts/configure_llm.py list      # List providers")
            print("  python3 scripts/configure_llm.py show      # Show current config")
    else:
        # Interactive configuration
        selector.configure(interactive=True)


if __name__ == "__main__":
    main()

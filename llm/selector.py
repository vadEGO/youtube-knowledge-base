"""LLM provider selector with interactive CLI and configuration management."""
import json
from pathlib import Path
from typing import Optional, Dict
from llm.providers import LLMProviderFactory, LLMProvider


class LLMSelector:
    """Manages LLM provider selection and configuration."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path or "config/llm_config.json")
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from file."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Could not load LLM config: {e}")
        return {}
    
    def _save_config(self):
        """Save configuration to file."""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get_provider(self) -> Optional[LLMProvider]:
        """Get the currently configured provider."""
        provider_name = self.config.get("provider")
        api_key = self.config.get("api_key")
        model = self.config.get("model")
        
        if not provider_name or not api_key:
            return None
        
        try:
            return LLMProviderFactory.create(
                provider_name=provider_name,
                api_key=api_key,
                model=model
            )
        except Exception as e:
            print(f"Error creating provider: {e}")
            return None
    
    def configure(self, provider_name: Optional[str] = None, api_key: Optional[str] = None, 
                  model: Optional[str] = None, interactive: bool = False):
        """Configure the LLM provider."""
        if interactive:
            self._interactive_config()
        else:
            if provider_name:
                self.config["provider"] = provider_name
            if api_key:
                self.config["api_key"] = api_key
            if model:
                self.config["model"] = model
            self._save_config()
    
    def _interactive_config(self):
        """Interactive configuration wizard."""
        print("\n" + "="*60)
        print("LLM Provider Configuration")
        print("="*60 + "\n")
        
        # Select provider
        providers = LLMProviderFactory.list_providers()
        print("Available providers:")
        for i, provider in enumerate(providers, 1):
            print(f"  {i}. {provider}")
        
        while True:
            try:
                choice = input(f"\nSelect provider (1-{len(providers)}) [current: {self.config.get('provider', 'none')}]: ").strip()
                if not choice and self.config.get("provider"):
                    provider_name = self.config["provider"]
                    break
                idx = int(choice) - 1
                if 0 <= idx < len(providers):
                    provider_name = providers[idx]
                    break
                print("Invalid selection. Please try again.")
            except ValueError:
                print("Please enter a number.")
        
        # Get API key
        current_key = self.config.get("api_key", "")
        if current_key:
            masked_key = current_key[:8] + "..." + current_key[-4:] if len(current_key) > 12 else "***"
            api_key = input(f"\nEnter API key [current: {masked_key}]: ").strip()
            if not api_key:
                api_key = current_key
        else:
            api_key = input(f"\nEnter API key: ").strip()
            if not api_key:
                print("API key is required!")
                return
        
        # Create temporary provider to list models
        try:
            temp_provider = LLMProviderFactory.create(provider_name, api_key)
            models = temp_provider.list_models()
            
            print(f"\nAvailable models for {provider_name}:")
            for i, model_name in enumerate(models[:20], 1):  # Show first 20
                print(f"  {i}. {model_name}")
            if len(models) > 20:
                print(f"  ... and {len(models) - 20} more")
            
            current_model = self.config.get("model", "")
            model_choice = input(f"\nSelect model (1-{min(20, len(models))}) or enter custom [current: {current_model}]: ").strip()
            
            if model_choice.isdigit():
                idx = int(model_choice) - 1
                if 0 <= idx < len(models):
                    model = models[idx]
                else:
                    model = current_model or models[0]
            elif model_choice:
                model = model_choice
            else:
                model = current_model or models[0]
        except Exception as e:
            print(f"Warning: Could not fetch models: {e}")
            model = input(f"Enter model name [current: {self.config.get('model', '')}]: ").strip()
            if not model:
                model = self.config.get("model", "")
        
        # Save configuration
        self.config["provider"] = provider_name
        self.config["api_key"] = api_key
        self.config["model"] = model
        self._save_config()
        
        print(f"\n✅ Configuration saved!")
        print(f"   Provider: {provider_name}")
        print(f"   Model: {model}")
        print(f"   Config file: {self.config_path}")
    
    def list_providers(self):
        """List all available providers."""
        return LLMProviderFactory.list_providers()
    
    def test_connection(self) -> bool:
        """Test the current provider configuration."""
        provider = self.get_provider()
        if not provider:
            print("❌ No provider configured. Run configuration first.")
            return False
        
        print(f"\n🧪 Testing {self.config.get('provider')} with model {self.config.get('model')}...")
        
        try:
            response = provider.generate("Say 'Hello' in one word.")
            print(f"✅ Connection successful!")
            print(f"   Response: {response}")
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False


def get_llm() -> Optional[LLMProvider]:
    """Convenience function to get the configured LLM provider."""
    selector = LLMSelector()
    return selector.get_provider()

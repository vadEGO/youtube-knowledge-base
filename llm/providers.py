"""LLM provider implementations for various AI services."""
from abc import ABC, abstractmethod
from typing import Dict, Optional, List
import requests
import json


class LLMProvider(ABC):
    """Base class for LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate a response from the LLM."""
        pass
    
    @abstractmethod
    def list_models(self) -> List[str]:
        """List available models for this provider."""
        pass


class OpenRouterProvider(LLMProvider):
    """OpenRouter provider - supports many models via unified API."""
    
    def __init__(self, api_key: str, model: str = "openai/gpt-4o-mini"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://openrouter.ai/api/v1"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate response using OpenRouter API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/youtube-knowledge-base",
            "X-Title": "YouTube Knowledge Base"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": self.model,
            "messages": messages,
            **kwargs
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def list_models(self) -> List[str]:
        """List available models from OpenRouter."""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
            }
            response = requests.get(
                f"{self.base_url}/models",
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            models_data = response.json()
            return [model["id"] for model in models_data.get("data", [])]
        except Exception as e:
            print(f"Error fetching OpenRouter models: {e}")
            # Return popular models as fallback
            return [
                "openai/gpt-4o",
                "openai/gpt-4o-mini",
                "openai/gpt-4-turbo",
                "anthropic/claude-3.5-sonnet",
                "anthropic/claude-3-opus",
                "google/gemini-pro-1.5",
                "meta-llama/llama-3.1-405b-instruct",
                "mistralai/mistral-large",
                "qwen/qwen-2.5-72b-instruct",
            ]


class KimiProvider(LLMProvider):
    """Kimi (Moonshot AI) provider."""
    
    def __init__(self, api_key: str, model: str = "moonshot-v1-8k"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.moonshot.cn/v1"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate response using Kimi API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": self.model,
            "messages": messages,
            **kwargs
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def list_models(self) -> List[str]:
        """List available Kimi models."""
        return [
            "moonshot-v1-8k",      # 8K context
            "moonshot-v1-32k",     # 32K context
            "moonshot-v1-128k",    # 128K context (long context)
        ]


class OpenAIProvider(LLMProvider):
    """OpenAI provider (direct API)."""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.openai.com/v1"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate response using OpenAI API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": self.model,
            "messages": messages,
            **kwargs
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def list_models(self) -> List[str]:
        """List available OpenAI models."""
        return [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-4",
            "gpt-3.5-turbo",
        ]


class AnthropicProvider(LLMProvider):
    """Anthropic Claude provider."""
    
    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.anthropic.com/v1"
    
    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate response using Anthropic API."""
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "max_tokens": kwargs.get("max_tokens", 4096),
            "messages": [{"role": "user", "content": prompt}]
        }
        
        if system_prompt:
            data["system"] = system_prompt
        
        response = requests.post(
            f"{self.base_url}/messages",
            headers=headers,
            json=data,
            timeout=60
        )
        response.raise_for_status()
        
        result = response.json()
        return result["content"][0]["text"]
    
    def list_models(self) -> List[str]:
        """List available Claude models."""
        return [
            "claude-3-5-sonnet-20241022",
            "claude-3-5-haiku-20241022",
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307",
        ]


class LLMProviderFactory:
    """Factory for creating LLM provider instances."""
    
    PROVIDERS = {
        "openrouter": OpenRouterProvider,
        "kimi": KimiProvider,
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
    }
    
    @classmethod
    def create(cls, provider_name: str, api_key: str, model: Optional[str] = None, **kwargs) -> LLMProvider:
        """Create a provider instance."""
        provider_name = provider_name.lower()
        
        if provider_name not in cls.PROVIDERS:
            raise ValueError(f"Unknown provider: {provider_name}. Available: {list(cls.PROVIDERS.keys())}")
        
        provider_class = cls.PROVIDERS[provider_name]
        
        # Set default model if not provided
        if not model:
            if provider_name == "openrouter":
                model = "openai/gpt-4o-mini"
            elif provider_name == "kimi":
                model = "moonshot-v1-8k"
            elif provider_name == "openai":
                model = "gpt-4o-mini"
            elif provider_name == "anthropic":
                model = "claude-3-5-sonnet-20241022"
        
        return provider_class(api_key=api_key, model=model, **kwargs)
    
    @classmethod
    def list_providers(cls) -> List[str]:
        """List available provider names."""
        return list(cls.PROVIDERS.keys())

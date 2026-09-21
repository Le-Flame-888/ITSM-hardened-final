from abc import ABC, abstractmethod
import os
from cryptography.fernet import Fernet
from decouple import config

class SecretProvider(ABC):
    """
    Abstract interface for secret management.
    Allows easy switching from local .env to AWS Secrets Manager or HashiCorp Vault.
    """

    @abstractmethod
    def get_secret(self, secret_name: str) -> str:
        """Retrieve a secret by its name."""
        pass

class LocalSecretProvider(SecretProvider):
    """
    V1 Implementation for development and initial deployment.
    Reads secrets from environment variables (.env).
    """

    def get_secret(self, secret_name: str) -> str:
        # In a real-world scenario, you might want to add caching or specific logic here
        return config(secret_name, default=None)

# Example of future Vault Provider
# class VaultSecretProvider(SecretProvider):
#     def __init__(self, vault_url, token):
#         self.client = hvac.Client(url=vault_url, token=token)
#     
#     def get_secret(self, secret_name: str) -> str:
#         response = self.client.secrets.kv.v2.read_secret_version(path=secret_name)
#         return response['data']['data']['value']

def get_default_provider() -> SecretProvider:
    """Factory method to get the active secret provider."""
    # Could check settings to return Local, Vault, AWS, etc.
    # e.g., if settings.SECRET_PROVIDER == 'VAULT': return VaultSecretProvider()
    return LocalSecretProvider()

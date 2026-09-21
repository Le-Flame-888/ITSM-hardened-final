import re
from typing import Tuple

class PolicyEngine:
    """
    Moteur centralisé pour évaluer les politiques de sécurité.
    """

    @classmethod
    def evaluate_password(cls, password: str) -> Tuple[bool, list]:
        """
        Évalue un mot de passe contre la politique active.
        Retourne (is_valid, list_of_errors).
        """
        from .models import PasswordPolicy
        
        policy = PasswordPolicy.objects.filter(is_active=True).first()
        if not policy:
            # Fallback securely si aucune politique n'est configurée en base
            policy = PasswordPolicy()
            
        errors = []
        if len(password) < policy.min_length:
            errors.append(f"Le mot de passe doit contenir au moins {policy.min_length} caractères.")
        if policy.require_uppercase and not re.search(r'[A-Z]', password):
            errors.append("Le mot de passe doit contenir au moins une lettre majuscule.")
        if policy.require_lowercase and not re.search(r'[a-z]', password):
            errors.append("Le mot de passe doit contenir au moins une lettre minuscule.")
        if policy.require_numbers and not re.search(r'\d', password):
            errors.append("Le mot de passe doit contenir au moins un chiffre.")
        if policy.require_special_chars and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("Le mot de passe doit contenir au moins un caractère spécial.")
            
        return len(errors) == 0, errors

    @classmethod
    def is_mfa_required(cls, user) -> bool:
        """
        Évalue si l'utilisateur doit configurer ou utiliser le MFA.
        """
        from .models import MfaPolicy
        policy = MfaPolicy.objects.filter(is_active=True).first()
        if not policy:
            return True # Fail securely
        
        if policy.enforce_for_all:
            return True
            
        # Logique supplémentaire (par rôle, direction, etc.)
        return False

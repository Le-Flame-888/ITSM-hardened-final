from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()

from django.contrib.auth.password_validation import validate_password

class PasswordPolicyTestCase(TestCase):
    def test_password_policy_validation(self):
        user = User(email="test@ministere.gov.ma", nom="Nom", prenom="Prenom", role="agent")

        # Valid password (12+ chars, uppercase, special character, digits)
        try:
            validate_password("SecurePass123!@#", user)
        except ValidationError:
            self.fail("Valid password raised ValidationError")

        # Too short password (< 12 characters)
        with self.assertRaises(ValidationError):
            validate_password("Short1!#", user)

        # No uppercase
        with self.assertRaises(ValidationError):
            validate_password("lowercase123!@#", user)

        # No special character
        with self.assertRaises(ValidationError):
            validate_password("NoSpecialChar123", user)


class JWTTokensTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@ministere.gov.ma",
            nom="Nom",
            prenom="Prenom",
            role="agent"
        )
        self.user.set_password("SecurePass123!@#")
        self.user.save()

    def test_obtain_token_with_custom_claims(self):
        url = reverse('v1:token_obtain_pair')
        response = self.client.post(url, {
            "email": "test@ministere.gov.ma",
            "password": "SecurePass123!@#"
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertIn("user", response.data)
        
        user_data = response.data["user"]
        self.assertEqual(user_data["email"], "test@ministere.gov.ma")
        self.assertEqual(user_data["role"], "agent")

"""
Regression tests for cross-cutting security controls that aren't owned by
any single app: response security headers (config/middleware.py) and JWT
refresh-token rotation/blacklisting (config/settings/base.py SIMPLE_JWT).
"""
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


class SecurityHeadersTests(APITestCase):
    def test_api_responses_carry_hardening_headers(self):
        response = self.client.get(reverse("v1:token_obtain_pair"))

        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertIn("Content-Security-Policy", response)
        self.assertIn("Permissions-Policy", response)


class JwtRotationSecurityTests(APITestCase):
    """
    SIMPLE_JWT has ROTATE_REFRESH_TOKENS=True and
    BLACKLIST_AFTER_ROTATION=True: every refresh should issue a new refresh
    token and invalidate the one that was used, so a stolen-then-reused
    refresh token is detectable/rejected rather than silently reusable
    forever.
    """

    def setUp(self):
        self.user = User.objects.create_user(
            email="jwt-target@example.test",
            password="SecurePass123!@#",
            nom="Target",
            prenom="User",
        )
        login_response = self.client.post(
            reverse("v1:token_obtain_pair"),
            {"email": self.user.email, "password": "SecurePass123!@#"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.refresh_token = login_response.data["refresh"]

    def test_refresh_rotates_and_returns_new_tokens(self):
        response = self.client.post(
            reverse("v1:token_refresh"),
            {"refresh": self.refresh_token},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        # Rotation must issue a genuinely different refresh token, not
        # reissue the same one.
        self.assertNotEqual(response.data["refresh"], self.refresh_token)

    def test_reusing_a_rotated_refresh_token_is_rejected(self):
        first_response = self.client.post(
            reverse("v1:token_refresh"),
            {"refresh": self.refresh_token},
            format="json",
        )
        self.assertEqual(first_response.status_code, status.HTTP_200_OK)

        # The original refresh token has now been rotated out and
        # blacklisted — replaying it (e.g. after theft) must fail.
        replay_response = self.client.post(
            reverse("v1:token_refresh"),
            {"refresh": self.refresh_token},
            format="json",
        )
        self.assertEqual(replay_response.status_code, status.HTTP_401_UNAUTHORIZED)

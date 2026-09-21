from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from authentication.serializers import LOGIN_FAILURE_THRESHOLD, _lockout_key


User = get_user_model()


class LoginLockoutSecurityTests(APITestCase):
    """
    Regression test for SEC: the login endpoint previously relied only on
    a per-IP throttle (spoofable via X-Forwarded-For) with no real
    account-level lockout, despite SECURITY.md documenting one.

    LoginRateThrottle (5/min, IP-scoped) is patched out here so the test
    isolates the account-level lockout added in
    CustomTokenObtainPairSerializer; both protections are still active
    together in the real view.
    """

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            email="lockout-target@example.test",
            password="SecurePass123!@#",
            nom="Target",
            prenom="User",
        )
        throttle_patcher = patch(
            "authentication.views.LoginRateThrottle.allow_request",
            return_value=True,
        )
        throttle_patcher.start()
        self.addCleanup(throttle_patcher.stop)

    def tearDown(self):
        cache.clear()

    def _attempt(self, password, email=None, **extra):
        return self.client.post(
            reverse("v1:token_obtain_pair"),
            {"email": email or self.user.email, "password": password},
            format="json",
            **extra,
        )

    def test_failed_attempts_below_threshold_do_not_lock_account(self):
        for _ in range(LOGIN_FAILURE_THRESHOLD - 1):
            response = self._attempt("wrong-password")
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # One below the threshold: the correct password must still work.
        response = self._attempt("SecurePass123!@#")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_account_locks_after_repeated_failed_logins(self):
        for _ in range(LOGIN_FAILURE_THRESHOLD):
            response = self._attempt("wrong-password")
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        # Even the correct password is now rejected while locked out.
        locked_response = self._attempt("SecurePass123!@#")
        self.assertEqual(locked_response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_correct_password_while_locked_is_rejected(self):
        for _ in range(LOGIN_FAILURE_THRESHOLD):
            self._attempt("wrong-password")

        response = self._attempt("SecurePass123!@#")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # No tokens should ever be issued while locked.
        self.assertNotIn("access", response.data)
        self.assertNotIn("refresh", response.data)

    def test_wrong_password_while_locked_returns_same_generic_message(self):
        for _ in range(LOGIN_FAILURE_THRESHOLD):
            self._attempt("wrong-password")

        wrong_while_locked = self._attempt("still-wrong")
        correct_while_locked = self._attempt("SecurePass123!@#")

        # Same status/shape regardless of whether the guessed password was
        # right or wrong once locked — an attacker (or the account holder)
        # cannot use the response to learn anything about the password.
        self.assertEqual(wrong_while_locked.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(correct_while_locked.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            wrong_while_locked.data["errors"], correct_while_locked.data["errors"]
        )
        self.assertEqual(
            wrong_while_locked.data["message"], correct_while_locked.data["message"]
        )

    def test_lockout_expires_after_ttl(self):
        for _ in range(LOGIN_FAILURE_THRESHOLD):
            self._attempt("wrong-password")

        # Confirm it's actually locked first.
        self.assertEqual(
            self._attempt("SecurePass123!@#").status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        # Simulate the Redis/cache TTL elapsing: the lockout key expiring
        # is the entire mechanism (there is no separate DB flag), so
        # removing it is equivalent to LOGIN_LOCKOUT_SECONDS passing.
        cache.delete(_lockout_key(self.user.email.strip().lower()))

        response = self._attempt("SecurePass123!@#")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_different_ip_cannot_bypass_lockout_for_same_account(self):
        for _ in range(LOGIN_FAILURE_THRESHOLD):
            self._attempt("wrong-password", REMOTE_ADDR="10.0.0.1")

        # Attacker rotates to a fresh source IP for the next guess. Lockout
        # is keyed by account (email), not by IP, so this must still fail.
        response = self._attempt("SecurePass123!@#", REMOTE_ADDR="203.0.113.77")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_successful_login_clears_failure_counter(self):
        for _ in range(3):
            self._attempt("wrong-password")

        success_response = self._attempt("SecurePass123!@#")
        self.assertEqual(success_response.status_code, status.HTTP_200_OK)

        # Counter reset: a couple more wrong guesses shouldn't trip the
        # lockout on their own.
        for _ in range(2):
            self._attempt("wrong-password")
        still_ok_response = self._attempt("SecurePass123!@#")
        self.assertEqual(still_ok_response.status_code, status.HTTP_200_OK)


class PublicRegistrationSecurityTests(APITestCase):
    def test_public_registration_cannot_assign_privileged_fields(self):
        response = self.client.post(
            reverse("v1:public_register"),
            {
                "email": "attacker@example.test",
                "nom": "Attack",
                "prenom": "User",
                "password": "SecurePass123!@#",
                "role": User.Role.SUPER_ADMIN,
                "direction": "00000000-0000-0000-0000-000000000001",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="attacker@example.test")
        self.assertEqual(user.role, User.Role.EMPLOYEE)
        self.assertIsNone(user.direction)


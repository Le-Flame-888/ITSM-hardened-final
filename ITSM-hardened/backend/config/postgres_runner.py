"""Run existing HTTP-oriented tests with production settings and HTTPS clients.

The database must be PostgreSQL. Use only a dedicated Redis and test database:
cache state is cleared between tests, but production throttles stay enabled.
"""
import unittest
from django.core.cache import cache
from django.db import connection
from django.test import TestCase, Client
from django.test.runner import DiscoverRunner
from rest_framework.test import APITestCase, APIClient


class HTTPSClient(Client):
    def generic(self, method, path, data='', content_type='application/octet-stream',
                secure=True, **extra):
        return super().generic(method, path, data, content_type, secure=True, **extra)


class HTTPSAPIClient(APIClient):
    def generic(self, method, path, data='', content_type='application/octet-stream',
                secure=True, **extra):
        return super().generic(method, path, data, content_type, secure=True, **extra)


class IsolatedCacheResult(unittest.TextTestResult):
    def startTest(self, test):
        cache.clear()
        super().startTest(test)


class PostgreSQLRunner(DiscoverRunner):
    def setup_test_environment(self, **kwargs):
        if connection.vendor != 'postgresql':
            raise RuntimeError('PostgreSQL verification must not run against SQLite.')
        super().setup_test_environment(**kwargs)
        self.old_clients = TestCase.client_class, APITestCase.client_class
        TestCase.client_class = HTTPSClient
        APITestCase.client_class = HTTPSAPIClient

    def teardown_test_environment(self, **kwargs):
        TestCase.client_class, APITestCase.client_class = self.old_clients
        super().teardown_test_environment(**kwargs)

    def get_resultclass(self):
        return IsolatedCacheResult

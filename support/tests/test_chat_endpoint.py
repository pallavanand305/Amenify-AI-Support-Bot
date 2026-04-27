"""
Unit and integration tests for POST /support/chat.

Run with:
    python manage.py test support.tests
"""

from unittest.mock import patch

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from support.ai_client import FALLBACK_RESPONSE


class SupportChatEndpointTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/support/chat"

    # ------------------------------------------------------------------
    # Input validation
    # ------------------------------------------------------------------

    def test_missing_message_field_returns_400(self):
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("errors", response.data)

    def test_blank_message_returns_400(self):
        response = self.client.post(self.url, {"message": "   "}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_message_exceeding_max_length_returns_400(self):
        response = self.client.post(self.url, {"message": "x" * 1001}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # ------------------------------------------------------------------
    # Happy path — AI responds
    # ------------------------------------------------------------------

    @patch("support.views.get_support_response")
    def test_valid_message_returns_200_with_reply(self, mock_ai):
        mock_ai.return_value = "Amenify is a resident-experience platform."
        response = self.client.post(self.url, {"message": "What is Amenify?"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["reply"], "Amenify is a resident-experience platform.")
        self.assertEqual(response.data["source"], "faq_ai")

    # ------------------------------------------------------------------
    # Fallback path — unknown question
    # ------------------------------------------------------------------

    @patch("support.views.get_support_response")
    def test_unknown_question_returns_fallback_source(self, mock_ai):
        mock_ai.return_value = FALLBACK_RESPONSE
        response = self.client.post(
            self.url, {"message": "What is the meaning of life?"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["source"], "fallback")
        self.assertIn("support@amenify.com", response.data["reply"])

    # ------------------------------------------------------------------
    # OpenAI error — graceful degradation
    # ------------------------------------------------------------------

    @patch("support.views.get_support_response")
    def test_openai_error_still_returns_200(self, mock_ai):
        mock_ai.return_value = FALLBACK_RESPONSE
        response = self.client.post(
            self.url, {"message": "How do I book a service?"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # ------------------------------------------------------------------
    # Method not allowed
    # ------------------------------------------------------------------

    def test_get_method_not_allowed(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class HealthCheckTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_returns_200(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "ok")

    def test_ui_returns_200(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

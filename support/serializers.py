"""Request / response serializers for the support chat endpoint."""

from rest_framework import serializers


class ChatRequestSerializer(serializers.Serializer):
    """Validates the incoming POST /support/chat payload."""

    message = serializers.CharField(
        min_length=1,
        max_length=1000,
        trim_whitespace=True,
        error_messages={
            "blank": "Message cannot be blank.",
            "max_length": "Message must be 1000 characters or fewer.",
            "min_length": "Message cannot be empty.",
        },
    )


class ChatResponseSerializer(serializers.Serializer):
    """Shapes the outgoing response payload."""

    reply = serializers.CharField()
    source = serializers.ChoiceField(choices=["faq_ai", "fallback"])

from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    """
    Serializer for Message model.
    """
    class Meta:
        model = Message
        fields = [
            'id',
            'sender',
            'content',
            'timestamp',
            'response_time_ms',
        ]
        read_only_fields = ['timestamp']


class ConversationSerializer(serializers.ModelSerializer):
    """
    Serializer for Conversation model with nested messages.
    """
    messages = MessageSerializer(many=True, read_only=True)
    message_count = serializers.ReadOnlyField()
    duration_minutes = serializers.ReadOnlyField()
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            'id',
            'session_id',
            'agent',
            'agent_name',
            'started_at',
            'ended_at',
            'status',
            'user_rating',
            'message_count',
            'duration_minutes',
            'messages',
        ]
        read_only_fields = ['started_at', 'session_id']


class ConversationListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for conversation listings.
    """
    message_count = serializers.ReadOnlyField()
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    
    class Meta:
        model = Conversation
        fields = [
            'id',
            'session_id',
            'agent_name',
            'started_at',
            'status',
            'message_count',
        ]


class ChatRequestSerializer(serializers.Serializer):
    """
    Serializer for incoming chat requests.
    """
    agent_id = serializers.IntegerField(
        help_text="ID of the agent to chat with"
    )
    session_id = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        default=None,
        help_text="Session ID for continuing a conversation"
    )
    message = serializers.CharField(
        help_text="The user's message"
    )
    
    def validate_message(self, value):
        """Ensure message is not empty or too long."""
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Message cannot be empty")
        if len(value) > 10000:
            raise serializers.ValidationError(
                "Message is too long (max 10000 characters)"
            )
        return value


class ChatResponseSerializer(serializers.Serializer):
    """
    Serializer for chat responses.
    """
    session_id = serializers.CharField()
    response = serializers.CharField()
    response_time_ms = serializers.IntegerField()

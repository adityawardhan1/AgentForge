from rest_framework import serializers
from .models import Agent


class AgentSerializer(serializers.ModelSerializer):
    """
    Serializer for Agent model with computed fields.
    """
    total_conversations = serializers.ReadOnlyField()
    average_messages_per_conversation = serializers.ReadOnlyField()
    
    class Meta:
        model = Agent
        fields = [
            'id',
            'name',
            'description',
            'system_prompt',
            'is_active',
            'temperature',
            'max_tokens',
            'total_conversations',
            'average_messages_per_conversation',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class AgentListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for agent listings.
    """
    total_conversations = serializers.ReadOnlyField()
    
    class Meta:
        model = Agent
        fields = [
            'id',
            'name',
            'description',
            'is_active',
            'total_conversations',
            'created_at',
        ]

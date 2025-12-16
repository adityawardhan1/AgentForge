from rest_framework import serializers
from .models import KnowledgeBase


class KnowledgeBaseSerializer(serializers.ModelSerializer):
    """
    Serializer for KnowledgeBase model.
    """
    text_length = serializers.ReadOnlyField()
    file_name = serializers.ReadOnlyField()
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    
    class Meta:
        model = KnowledgeBase
        fields = [
            'id',
            'agent',
            'agent_name',
            'title',
            'file',
            'file_name',
            'extracted_text',
            'text_length',
            'uploaded_at',
            'is_active',
        ]
        read_only_fields = ['uploaded_at', 'extracted_text']
        extra_kwargs = {
            'file': {'required': True}
        }


class KnowledgeBaseListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for knowledge base listings.
    """
    text_length = serializers.ReadOnlyField()
    file_name = serializers.ReadOnlyField()
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    
    class Meta:
        model = KnowledgeBase
        fields = [
            'id',
            'agent',
            'agent_name',
            'title',
            'file_name',
            'text_length',
            'uploaded_at',
            'is_active',
        ]

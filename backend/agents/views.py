from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg, Count

from .models import Agent
from .serializers import AgentSerializer, AgentListSerializer
from conversations.models import Message


class AgentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for CRUD operations on agents.
    
    Endpoints:
    - GET /api/agents/ - List all agents
    - POST /api/agents/ - Create a new agent
    - GET /api/agents/{id}/ - Retrieve an agent
    - PUT /api/agents/{id}/ - Update an agent
    - PATCH /api/agents/{id}/ - Partial update an agent
    - DELETE /api/agents/{id}/ - Delete an agent
    - GET /api/agents/{id}/stats/ - Get agent statistics
    """
    queryset = Agent.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AgentListSerializer
        return AgentSerializer
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """
        Get detailed statistics for a specific agent.
        
        Returns:
        - total_conversations: Total number of conversations
        - total_messages: Total number of messages
        - average_rating: Average user rating (1-5)
        - average_response_time_ms: Average AI response time
        - resolution_rate: Percentage of resolved conversations
        """
        agent = self.get_object()
        
        conversations = agent.conversations.all()
        total_conversations = conversations.count()
        
        # Calculate average rating from rated conversations
        rated_conversations = conversations.filter(user_rating__isnull=False)
        avg_rating = rated_conversations.aggregate(
            Avg('user_rating')
        )['user_rating__avg']
        
        # Calculate total messages for this agent
        total_messages = Message.objects.filter(
            conversation__agent=agent
        ).count()
        
        # Calculate average response time from agent messages
        agent_messages = Message.objects.filter(
            conversation__agent=agent,
            sender='agent',
            response_time_ms__isnull=False
        )
        avg_response_time = agent_messages.aggregate(
            Avg('response_time_ms')
        )['response_time_ms__avg']
        
        # Calculate resolution rate
        resolved_count = conversations.filter(status='resolved').count()
        resolution_rate = (
            (resolved_count / total_conversations * 100)
            if total_conversations > 0 else 0
        )
        
        return Response({
            'total_conversations': total_conversations,
            'total_messages': total_messages,
            'average_rating': round(avg_rating, 2) if avg_rating else None,
            'average_response_time_ms': (
                round(avg_response_time) if avg_response_time else None
            ),
            'resolution_rate': round(resolution_rate, 2),
        })

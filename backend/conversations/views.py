import uuid
import logging

from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from django.utils import timezone

from .models import Conversation, Message
from .serializers import (
    ConversationSerializer,
    ConversationListSerializer,
    ChatRequestSerializer,
    ChatResponseSerializer,
)
from .ai_service import get_ai_response, extract_relevant_knowledge
from agents.models import Agent

logger = logging.getLogger(__name__)


@api_view(['POST'])
def chat(request):
    """
    Handle chat messages and return AI responses.
    
    Expected payload:
    {
        "agent_id": 1,
        "session_id": "uuid-string",  // Optional, creates new if not provided
        "message": "User's message"
    }
    
    Returns:
    {
        "session_id": "uuid-string",
        "response": "Agent's response",
        "response_time_ms": 234
    }
    """
    logger.info(f"Chat request received: {request.data}")
    
    serializer = ChatRequestSerializer(data=request.data)
    if not serializer.is_valid():
        logger.error(f"Chat serializer errors: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    agent_id = serializer.validated_data['agent_id']
    session_id = serializer.validated_data.get('session_id') or str(uuid.uuid4())
    user_message = serializer.validated_data['message']
    
    try:
        # Get the agent
        try:
            agent = Agent.objects.get(id=agent_id, is_active=True)
        except Agent.DoesNotExist:
            return Response(
                {'error': 'Agent not found or inactive'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get or create conversation
        conversation, created = Conversation.objects.get_or_create(
            session_id=session_id,
            defaults={'agent': agent}
        )
        
        if created:
            logger.info(f"New conversation started: {session_id}")
        
        # Save user message
        Message.objects.create(
            conversation=conversation,
            sender='user',
            content=user_message
        )
        
        # Get conversation history
        history = list(conversation.messages.all())
        
        # Get relevant knowledge base content
        knowledge_context = extract_relevant_knowledge(agent, user_message)
        
        # Get AI response
        ai_response, response_time = get_ai_response(
            system_prompt=agent.system_prompt,
            conversation_history=history,
            user_message=user_message,
            knowledge_context=knowledge_context,
            temperature=agent.temperature,
            max_tokens=agent.max_tokens
        )
        
        # Save agent message
        Message.objects.create(
            conversation=conversation,
            sender='agent',
            content=ai_response,
            response_time_ms=response_time
        )
        
        response_data = ChatResponseSerializer({
            'session_id': session_id,
            'response': ai_response,
            'response_time_ms': response_time
        }).data
        
        return Response(response_data)
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        return Response(
            {'error': 'An unexpected error occurred. Please try again.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class ConversationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for listing and retrieving conversations.
    
    Endpoints:
    - GET /api/conversations/ - List all conversations
    - GET /api/conversations/{id}/ - Retrieve a conversation with messages
    - POST /api/conversations/{id}/end/ - End a conversation
    - POST /api/conversations/{id}/rate/ - Rate a conversation
    """
    queryset = Conversation.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ConversationListSerializer
        return ConversationSerializer
    
    @action(detail=True, methods=['post'])
    def end(self, request, pk=None):
        """
        End a conversation and optionally mark as resolved.
        
        Optional payload:
        {
            "status": "resolved" | "escalated"
        }
        """
        conversation = self.get_object()
        
        if conversation.ended_at:
            return Response(
                {'error': 'Conversation is already ended'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        conversation.ended_at = timezone.now()
        conversation.status = request.data.get('status', 'resolved')
        conversation.save()
        
        logger.info(f"Conversation {conversation.session_id} ended")
        
        return Response({
            'status': 'success',
            'message': 'Conversation ended',
            'duration_minutes': conversation.duration_minutes
        })
    
    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        """
        Rate a conversation.
        
        Expected payload:
        {
            "rating": 1-5
        }
        """
        conversation = self.get_object()
        
        rating = request.data.get('rating')
        if rating is None:
            return Response(
                {'error': 'Rating is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            rating = int(rating)
            if not 1 <= rating <= 5:
                raise ValueError()
        except (TypeError, ValueError):
            return Response(
                {'error': 'Rating must be an integer between 1 and 5'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        conversation.user_rating = rating
        conversation.save()
        
        return Response({
            'status': 'success',
            'message': f'Conversation rated {rating}/5'
        })

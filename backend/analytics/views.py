"""
Analytics views for dashboard metrics and reporting.
"""

from datetime import timedelta
from django.db.models import Count, Avg, Q
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from agents.models import Agent
from conversations.models import Conversation, Message


@api_view(['GET'])
def dashboard_analytics(request):
    """
    Get comprehensive analytics for the dashboard.
    
    Query Parameters:
    - days: Number of days for timeline (default: 7)
    
    Returns:
    - overview: Overall platform statistics
    - messages_by_agent: Top 5 agents by message count
    - conversations_timeline: Daily conversation counts
    - status_breakdown: Conversation status distribution
    """
    days = int(request.query_params.get('days', 7))
    
    today = timezone.now().date()
    start_date = today - timedelta(days=days)
    
    # Overall statistics
    total_agents = Agent.objects.filter(is_active=True).count()
    total_conversations = Conversation.objects.count()
    total_messages = Message.objects.count()
    
    # Recent activity
    recent_conversations = Conversation.objects.filter(
        started_at__date__gte=start_date
    ).count()
    
    # Average metrics
    avg_rating = Conversation.objects.filter(
        user_rating__isnull=False
    ).aggregate(Avg('user_rating'))['user_rating__avg']
    
    avg_response_time = Message.objects.filter(
        sender='agent',
        response_time_ms__isnull=False
    ).aggregate(Avg('response_time_ms'))['response_time_ms__avg']
    
    # Resolution rate
    resolved_count = Conversation.objects.filter(status='resolved').count()
    resolution_rate = (
        (resolved_count / total_conversations * 100)
        if total_conversations > 0 else 0
    )
    
    # Messages per agent (top 5)
    messages_by_agent = Agent.objects.annotate(
        message_count=Count('conversations__messages')
    ).values('id', 'name', 'message_count').order_by('-message_count')[:5]
    
    # Conversations over time
    conversations_timeline = []
    for i in range(days):
        date = today - timedelta(days=i)
        count = Conversation.objects.filter(
            started_at__date=date
        ).count()
        conversations_timeline.append({
            'date': date.strftime('%Y-%m-%d'),
            'day': date.strftime('%a'),
            'count': count
        })
    
    # Reverse to show oldest first
    conversations_timeline.reverse()
    
    # Status breakdown
    status_breakdown = list(
        Conversation.objects.values('status')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    
    return Response({
        'overview': {
            'total_agents': total_agents,
            'total_conversations': total_conversations,
            'total_messages': total_messages,
            'recent_conversations': recent_conversations,
            'average_rating': round(avg_rating, 2) if avg_rating else None,
            'average_response_time_ms': (
                round(avg_response_time) if avg_response_time else None
            ),
            'resolution_rate': round(resolution_rate, 2),
        },
        'messages_by_agent': list(messages_by_agent),
        'conversations_timeline': conversations_timeline,
        'status_breakdown': status_breakdown,
    })


@api_view(['GET'])
def agent_analytics(request, agent_id):
    """
    Get detailed analytics for a specific agent.
    
    URL Parameters:
    - agent_id: ID of the agent
    
    Query Parameters:
    - days: Number of days for timeline (default: 7)
    """
    try:
        agent = Agent.objects.get(id=agent_id)
    except Agent.DoesNotExist:
        return Response({'error': 'Agent not found'}, status=404)
    
    days = int(request.query_params.get('days', 7))
    today = timezone.now().date()
    start_date = today - timedelta(days=days)
    
    conversations = agent.conversations.all()
    
    # Basic stats
    total_conversations = conversations.count()
    total_messages = Message.objects.filter(
        conversation__agent=agent
    ).count()
    
    # Ratings
    rated = conversations.filter(user_rating__isnull=False)
    avg_rating = rated.aggregate(Avg('user_rating'))['user_rating__avg']
    rating_distribution = list(
        rated.values('user_rating')
        .annotate(count=Count('id'))
        .order_by('user_rating')
    )
    
    # Response times
    agent_messages = Message.objects.filter(
        conversation__agent=agent,
        sender='agent',
        response_time_ms__isnull=False
    )
    avg_response_time = agent_messages.aggregate(
        Avg('response_time_ms')
    )['response_time_ms__avg']
    
    # Conversations timeline
    timeline = []
    for i in range(days):
        date = today - timedelta(days=i)
        count = conversations.filter(started_at__date=date).count()
        timeline.append({
            'date': date.strftime('%Y-%m-%d'),
            'count': count
        })
    timeline.reverse()
    
    return Response({
        'agent': {
            'id': agent.id,
            'name': agent.name,
        },
        'stats': {
            'total_conversations': total_conversations,
            'total_messages': total_messages,
            'average_rating': round(avg_rating, 2) if avg_rating else None,
            'average_response_time_ms': (
                round(avg_response_time) if avg_response_time else None
            ),
        },
        'rating_distribution': rating_distribution,
        'conversations_timeline': timeline,
    })

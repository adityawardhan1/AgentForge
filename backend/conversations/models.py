from django.db import models
from agents.models import Agent


class Conversation(models.Model):
    """
    Represents a chat session between a user and an AI agent.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('resolved', 'Resolved'),
        ('escalated', 'Escalated'),
    ]
    
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name='conversations'
    )
    session_id = models.CharField(max_length=100, unique=True, db_index=True)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    user_rating = models.IntegerField(
        null=True,
        blank=True,
        help_text="User satisfaction rating (1-5 stars)"
    )
    
    class Meta:
        ordering = ['-started_at']
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'
    
    def __str__(self):
        return f"Conversation {self.session_id[:8]}... with {self.agent.name}"
    
    @property
    def message_count(self):
        """Return the total number of messages in this conversation."""
        return self.messages.count()
    
    @property
    def duration_minutes(self):
        """Calculate conversation duration in minutes."""
        if self.ended_at:
            delta = self.ended_at - self.started_at
            return round(delta.total_seconds() / 60, 2)
        return None


class Message(models.Model):
    """
    Represents a single message in a conversation.
    """
    SENDER_CHOICES = [
        ('user', 'User'),
        ('agent', 'Agent'),
    ]
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    response_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="AI response time in milliseconds"
    )
    
    class Meta:
        ordering = ['timestamp']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
    
    def __str__(self):
        return f"{self.sender}: {self.content[:50]}..."

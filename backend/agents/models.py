from django.db import models


class Agent(models.Model):
    """
    Represents an AI customer support agent with configurable behavior.
    """
    name = models.CharField(max_length=200)
    description = models.TextField()
    system_prompt = models.TextField(
        help_text="Instructions for how the agent should behave"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # AI Configuration
    temperature = models.FloatField(
        default=0.7,
        help_text="Controls randomness (0 = focused, 1 = creative)"
    )
    max_tokens = models.IntegerField(
        default=500,
        help_text="Maximum response length"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Agent'
        verbose_name_plural = 'Agents'
    
    def __str__(self):
        return self.name
    
    @property
    def total_conversations(self):
        """Return the total number of conversations for this agent."""
        return self.conversations.count()
    
    @property
    def average_messages_per_conversation(self):
        """Calculate average messages per conversation."""
        conversations = self.conversations.all()
        if not conversations.exists():
            return 0
        
        total_messages = sum(conv.message_count for conv in conversations)
        return round(total_messages / conversations.count(), 2)

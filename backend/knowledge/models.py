from django.db import models
from agents.models import Agent


class KnowledgeBase(models.Model):
    """
    Represents a knowledge base document (PDF) for an agent.
    
    The extracted text from the PDF is stored and used to provide
    context to the AI agent during conversations.
    """
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name='knowledge_bases'
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='knowledge_bases/')
    extracted_text = models.TextField(
        blank=True,
        help_text="Automatically extracted text from PDF"
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this knowledge base is used in conversations"
    )
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Knowledge Base'
        verbose_name_plural = 'Knowledge Bases'
    
    def __str__(self):
        return f"{self.title} for {self.agent.name}"
    
    @property
    def text_length(self):
        """Return the length of extracted text in characters."""
        return len(self.extracted_text) if self.extracted_text else 0
    
    @property
    def file_name(self):
        """Return just the filename without the full path."""
        if self.file:
            return self.file.name.split('/')[-1]
        return None

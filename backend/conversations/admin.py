from django.contrib import admin
from .models import Conversation, Message


class MessageInline(admin.TabularInline):
    model = Message
    readonly_fields = ['sender', 'content', 'timestamp', 'response_time_ms']
    extra = 0
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = [
        'session_id_short',
        'agent',
        'status',
        'message_count',
        'user_rating',
        'started_at',
    ]
    list_filter = ['status', 'agent', 'started_at']
    search_fields = ['session_id', 'agent__name']
    readonly_fields = ['session_id', 'started_at', 'ended_at', 'message_count']
    inlines = [MessageInline]
    
    def session_id_short(self, obj):
        return f"{obj.session_id[:8]}..."
    session_id_short.short_description = 'Session ID'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation_short', 'sender', 'content_preview', 'timestamp']
    list_filter = ['sender', 'timestamp']
    search_fields = ['content', 'conversation__session_id']
    readonly_fields = ['conversation', 'sender', 'content', 'timestamp', 'response_time_ms']
    
    def conversation_short(self, obj):
        return f"{obj.conversation.session_id[:8]}..."
    conversation_short.short_description = 'Conversation'
    
    def content_preview(self, obj):
        return f"{obj.content[:50]}..." if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

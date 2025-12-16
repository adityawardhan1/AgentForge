from django.contrib import admin
from .models import KnowledgeBase


@admin.register(KnowledgeBase)
class KnowledgeBaseAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'agent',
        'file_name',
        'text_length',
        'is_active',
        'uploaded_at',
    ]
    list_filter = ['is_active', 'agent', 'uploaded_at']
    search_fields = ['title', 'agent__name', 'extracted_text']
    readonly_fields = ['uploaded_at', 'text_length', 'file_name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('agent', 'title', 'file', 'is_active')
        }),
        ('Extracted Content', {
            'fields': ('extracted_text',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('uploaded_at', 'file_name', 'text_length'),
            'classes': ('collapse',)
        }),
    )

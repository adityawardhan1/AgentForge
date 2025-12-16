import logging

from rest_framework import viewsets, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

from .models import KnowledgeBase
from .serializers import KnowledgeBaseSerializer, KnowledgeBaseListSerializer
from .pdf_processor import extract_text_from_pdf

logger = logging.getLogger(__name__)


class KnowledgeBaseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing knowledge base documents.
    
    Endpoints:
    - GET /api/knowledge/ - List all knowledge bases
    - POST /api/knowledge/ - Upload a new knowledge base (PDF)
    - GET /api/knowledge/{id}/ - Retrieve a knowledge base
    - PUT /api/knowledge/{id}/ - Update a knowledge base
    - DELETE /api/knowledge/{id}/ - Delete a knowledge base
    """
    queryset = KnowledgeBase.objects.all()
    parser_classes = (MultiPartParser, FormParser)
    
    def get_serializer_class(self):
        if self.action == 'list':
            return KnowledgeBaseListSerializer
        return KnowledgeBaseSerializer
    
    def get_queryset(self):
        """Optionally filter by agent."""
        queryset = KnowledgeBase.objects.all()
        agent_id = self.request.query_params.get('agent')
        
        if agent_id:
            queryset = queryset.filter(agent_id=agent_id)
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Handle file upload and extract text from PDF.
        """
        instance = serializer.save()
        
        # Extract text from PDF if applicable
        if instance.file and instance.file.name.lower().endswith('.pdf'):
            try:
                extracted_text = extract_text_from_pdf(instance.file.path)
                instance.extracted_text = extracted_text
                instance.save()
                logger.info(
                    f"Extracted {len(extracted_text)} chars from {instance.title}"
                )
            except Exception as e:
                logger.error(f"Error extracting PDF text: {str(e)}")
                # Don't fail the upload, just log the error
    
    def perform_update(self, serializer):
        """
        Handle file update and re-extract text if file changed.
        """
        instance = serializer.save()
        
        # Check if file was updated
        if 'file' in self.request.FILES:
            if instance.file and instance.file.name.lower().endswith('.pdf'):
                try:
                    extracted_text = extract_text_from_pdf(instance.file.path)
                    instance.extracted_text = extracted_text
                    instance.save()
                except Exception as e:
                    logger.error(f"Error extracting PDF text: {str(e)}")
    
    def create(self, request, *args, **kwargs):
        """
        Override create to provide better error messages.
        """
        if 'file' not in request.FILES:
            return Response(
                {'error': 'A PDF file is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        file = request.FILES['file']
        if not file.name.lower().endswith('.pdf'):
            return Response(
                {'error': 'Only PDF files are supported'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return super().create(request, *args, **kwargs)

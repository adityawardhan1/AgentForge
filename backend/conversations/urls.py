from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConversationViewSet, chat

router = DefaultRouter()
router.register(r'', ConversationViewSet, basename='conversation')

urlpatterns = [
    path('chat/', chat, name='chat'),
    path('', include(router.urls)),
]

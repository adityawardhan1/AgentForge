from django.urls import path
from .views import dashboard_analytics, agent_analytics

urlpatterns = [
    path('dashboard/', dashboard_analytics, name='dashboard-analytics'),
    path('agent/<int:agent_id>/', agent_analytics, name='agent-analytics'),
]

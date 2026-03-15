from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CampaignViewSet, CharacterViewSet
from choices.views import ChoiceViewSet

# Main router for campaigns and characters
router = DefaultRouter()
router.register(r'campaigns', CampaignViewSet, basename='campaign')
router.register(r'characters', CharacterViewSet, basename='character')

# Manual nested URLs for choices
urlpatterns = [
    path('', include(router.urls)),
    path('campaigns/<int:campaign_pk>/choices/', ChoiceViewSet.as_view({
        'get': 'list',
        'post': 'create'
    }), name='campaign-choices-list'),
    path('campaigns/<int:campaign_pk>/choices/<int:pk>/', ChoiceViewSet.as_view({
        'get': 'retrieve',
        'put': 'update',
        'patch': 'partial_update',
        'delete': 'destroy'
    }), name='campaign-choices-detail'),
]

"""
VibeWear AI - Services Module
=============================
External service integrations and AI logic.
"""

from services.weather_service import weather_service, WeatherService
from services.ai_recommendation import ai_engine, AIRecommendationEngine
from services.email_service import email_service

__all__ = ['weather_service', 'WeatherService', 'ai_engine', 'AIRecommendationEngine', 'email_service']
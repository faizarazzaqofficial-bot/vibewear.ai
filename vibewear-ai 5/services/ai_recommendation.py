"""
VibeWear AI - AI Recommendation Service
=======================================
Intelligent outfit recommendation engine using rule-based AI and ML concepts.
"""

import random
from itertools import combinations
from collections import defaultdict
from config import (
    COLOR_COMPATIBILITY, 
    CLOTHING_CATEGORIES, 
    WEATHER_RECOMMENDATIONS,
    AI_CONFIG
)
from services.weather_service import weather_service


class AIRecommendationEngine:
    """
    AI Recommendation Engine
    ========================
    Generates intelligent outfit recommendations based on:
    - User's wardrobe inventory
    - Weather conditions
    - Occasion type
    - Color compatibility
    - Style preferences
    """
    
    def __init__(self):
        self.color_matrix = COLOR_COMPATIBILITY
        self.categories = CLOTHING_CATEGORIES
        self.weather_rules = WEATHER_RECOMMENDATIONS
        self.config = AI_CONFIG
    
    def generate_outfits(self, user, weather_data=None, occasion='casual', count=5):
        """
        Generate outfit recommendations for a user.
        
        Args:
            user: User model instance
            weather_data: Optional weather data dictionary
            occasion: Occasion type (casual, formal, business, etc.)
            count: Number of outfits to generate
        
        Returns:
            list: List of outfit recommendations
        """
        # Get user's wardrobe
        wardrobe = user.clothing_items.all()
        
        if len(wardrobe) < self.config['min_items_for_outfit']:
            return {
                'success': False,
                'message': 'Not enough items in wardrobe. Add at least 2 items.',
                'outfits': []
            }
        
        # Get weather category
        weather_category = 'mild'
        if weather_data:
            weather_category = weather_service.get_weather_category(
                weather_data['temperature'],
                weather_data['condition']
            )
        
        # Get weather rules
        weather_rule = self.weather_rules.get(weather_category, self.weather_rules['mild'])
        
        # Organize wardrobe by category
        wardrobe_by_category = self._organize_wardrobe(wardrobe)
        
        # Generate outfit combinations
        outfits = self._generate_combinations(
            wardrobe_by_category,
            weather_rule,
            occasion,
            count,
            weather_category
        )
        
        # Score and rank outfits
        scored_outfits = []
        for outfit in outfits:
            score = self._calculate_outfit_score(outfit, weather_data, occasion, user)
            scored_outfits.append({
                'items': outfit,
                'score': score,
                'confidence': self._get_confidence_label(score)
            })
        
        # Sort by score
        scored_outfits.sort(key=lambda x: x['score'], reverse=True)
        
        # Get missing item suggestions
        missing_suggestions = self._suggest_missing_items(
            wardrobe_by_category,
            weather_rule,
            occasion
        )
        
        return {
            'success': True,
            'weather_category': weather_category,
            'occasion': occasion,
            'outfits': scored_outfits[:count],
            'missing_suggestions': missing_suggestions
        }
    
    def _organize_wardrobe(self, wardrobe):
        """Organize wardrobe items by category."""
        organized = defaultdict(list)
        for item in wardrobe:
            organized[item.category].append(item)
        return dict(organized)
    
    # Season/material suitability for weather-aware filtering
    WEATHER_SEASON_MAP = {
        'hot':      {'preferred_seasons': ['summer', 'all-season', 'all_season'], 'avoid_seasons': ['winter'], 'avoid_materials': ['wool', 'fleece', 'leather', 'down']},
        'warm':     {'preferred_seasons': ['summer', 'spring', 'all-season', 'all_season'], 'avoid_seasons': ['winter'], 'avoid_materials': ['wool', 'fleece', 'down']},
        'mild':     {'preferred_seasons': ['spring', 'fall', 'all-season', 'all_season', 'summer', 'winter'], 'avoid_seasons': [], 'avoid_materials': []},
        'cold':     {'preferred_seasons': ['winter', 'fall', 'all-season', 'all_season'], 'avoid_seasons': ['summer'], 'avoid_materials': ['linen']},
        'freezing': {'preferred_seasons': ['winter', 'all-season', 'all_season'], 'avoid_seasons': ['summer', 'spring'], 'avoid_materials': ['linen', 'silk']},
    }

    # Related occasions for smarter fallback
    RELATED_OCCASIONS = {
        'casual':          ['outdoor', 'travel'],
        'formal':          ['business', 'date', 'party'],
        'business':        ['formal', 'business_casual'],
        'business_casual': ['business', 'casual'],
        'party':           ['date', 'formal'],
        'date':            ['party', 'formal', 'casual'],
        'workout':         [],
        'travel':          ['casual', 'outdoor'],
        'outdoor':         ['casual', 'travel'],
    }

    def _filter_items_for_weather(self, items, weather_category):
        """Filter items that are inappropriate for the current weather."""
        rules = self.WEATHER_SEASON_MAP.get(weather_category, self.WEATHER_SEASON_MAP['mild'])
        avoid_seasons = rules['avoid_seasons']
        avoid_materials = rules['avoid_materials']

        filtered = []
        for item in items:
            season = (item.season or '').lower().replace(' ', '_')
            material = (item.material or '').lower()
            if season in avoid_seasons:
                continue
            if material in avoid_materials:
                continue
            filtered.append(item)
        # If filtering removed everything, fall back to originals to avoid empty sets
        return filtered if filtered else items

    def _pick_occasion_items(self, items, occasion):
        """Pick items matching the occasion, with smart fallback."""
        # Exact match
        matched = [i for i in items if i.occasion == occasion]
        if matched:
            return matched
        # Related occasions
        related = self.RELATED_OCCASIONS.get(occasion, [])
        for rel in related:
            matched = [i for i in items if i.occasion == rel]
            if matched:
                return matched
        # Fall back to items with no specific occasion, then everything
        neutral = [i for i in items if not i.occasion]
        return neutral if neutral else items

    def _generate_combinations(self, wardrobe_by_category, weather_rule, occasion, count, weather_category='mild'):
        """Generate valid outfit combinations."""
        outfits = []
        
        # Get preferred categories based on weather
        preferred_categories = weather_rule.get('preferred_categories', 
                                                 ['tops', 'bottoms', 'footwear'])
        avoid_categories = weather_rule.get('avoid_categories', [])
        
        # Filter categories
        available_categories = [c for c in preferred_categories 
                               if c not in avoid_categories and c in wardrobe_by_category]
        
        # Generate outfits
        for _ in range(count * 4):  # Generate extra for filtering and dedup
            outfit = []
            used_categories = set()
            
            # Decide base structure: dress vs top+bottom
            has_dresses = 'dresses' in available_categories and 'dresses' in wardrobe_by_category and wardrobe_by_category['dresses']
            use_dress = False
            if has_dresses:
                use_dress = random.choice([True, False])
            
            if use_dress:
                target_categories = [c for c in available_categories if c not in ['tops', 'bottoms']]
            else:
                target_categories = [c for c in available_categories if c != 'dresses']

            # Try to build a complete outfit
            for category in target_categories:
                if category in wardrobe_by_category and wardrobe_by_category[category]:
                    items = wardrobe_by_category[category]
                    # Filter by weather suitability (season + material)
                    items = self._filter_items_for_weather(items, weather_category)
                    # Filter by occasion with smart fallback
                    items = self._pick_occasion_items(items, occasion)
                    
                    if items:
                        item = random.choice(items)
                        if item.category not in used_categories:
                            outfit.append(item)
                            used_categories.add(item.category)
            
            # Validate outfit completeness
            if self._is_valid_outfit(outfit, weather_rule):
                outfits.append(outfit)
        
        # Remove duplicates
        unique_outfits = []
        seen = set()
        for outfit in outfits:
            outfit_key = tuple(sorted([item.id for item in outfit]))
            if outfit_key not in seen:
                seen.add(outfit_key)
                unique_outfits.append(outfit)
        
        return unique_outfits[:count * 2]
    
    def _is_valid_outfit(self, outfit, weather_rule):
        """Check if outfit meets minimum requirements."""
        if len(outfit) < 2:
            return False
        
        categories = [item.category for item in outfit]
        
        # Check required categories
        required = weather_rule.get('required_categories', [])
        for req in required:
            if req not in categories:
                return False
        
        # Basic outfit structure: need at least top + bottom OR a dress
        has_top = 'tops' in categories
        has_bottom = 'bottoms' in categories
        has_dress = 'dresses' in categories
        
        return (has_top and has_bottom) or has_dress
    
    def _calculate_outfit_score(self, outfit, weather_data, occasion, user):
        """
        Calculate a score for an outfit based on multiple factors.
        Returns score between 0 and 1.
        
        Weights (sum to 1.0):
          - Color compatibility: 0.25
          - Weather fit:         0.25
          - Occasion match:      0.20
          - Style preference:    0.15
          - Completeness:        0.10
          - Favorite bonus:      0.05
        """
        # Color compatibility (0-1)
        color_score = self._calculate_color_score(outfit)
        
        # Weather appropriateness (0-1)
        weather_score = self._calculate_weather_score(outfit, weather_data)
        
        # Occasion match (0-1)
        occasion_score = self._calculate_occasion_score(outfit, occasion)
        
        # Style preference (0-1)
        style_score = self._calculate_style_score(outfit, user)
        
        # Completeness (0-1) — ideal outfit has ~4 items
        completeness = min(len(outfit) / 4.0, 1.0)
        
        # Favorite bonus (0-1)
        fav_count = sum(1 for item in outfit if item.is_favorite)
        favorite_score = min(fav_count / max(len(outfit), 1), 1.0)
        
        total = (
            color_score    * 0.25 +
            weather_score  * 0.25 +
            occasion_score * 0.20 +
            style_score    * 0.15 +
            completeness   * 0.10 +
            favorite_score * 0.05
        )
        
        return max(0.0, min(total, 1.0))
    
    def _calculate_color_score(self, outfit):
        """Calculate color compatibility score."""
        if len(outfit) < 2:
            return 0.5
        
        colors = [item.color for item in outfit if item.color]
        if len(colors) < 2:
            return 0.5
        
        compatible_pairs = 0
        total_pairs = 0
        
        for i, color1 in enumerate(colors):
            for color2 in colors[i+1:]:
                total_pairs += 1
                if self._are_colors_compatible(color1, color2):
                    compatible_pairs += 1
        
        return compatible_pairs / total_pairs if total_pairs > 0 else 0.5
    
    def _are_colors_compatible(self, color1, color2):
        """Check if two colors are compatible."""
        color1 = color1.lower().replace(' ', '_')
        color2 = color2.lower().replace(' ', '_')
        
        if color1 == color2:
            return True  # Monochromatic is fine
        
        compatible = self.color_matrix.get(color1, [])
        return color2 in compatible
    
    def _calculate_weather_score(self, outfit, weather_data):
        """Calculate weather appropriateness score."""
        if not weather_data:
            return 0.7  # Neutral if no weather data
        
        temp = weather_data['temperature']
        condition = weather_data['condition']
        
        score = 0.7  # Base score
        
        # Check for outerwear in cold weather
        has_outerwear = any(item.category == 'outerwear' for item in outfit)
        if temp < 10 and not has_outerwear:
            score -= 0.3
        elif temp > 25 and has_outerwear:
            score -= 0.2
        
        # Check for appropriate footwear
        has_sandals = any(item.subcategory == 'sandals' for item in outfit)
        if temp < 5 and has_sandals:
            score -= 0.4
        
        # Rain check
        if condition == 'rainy':
            has_rain_gear = any(item.subcategory in ['raincoat', 'boots'] 
                              for item in outfit)
            if has_rain_gear:
                score += 0.2
        
        return max(0, min(score, 1.0))
    
    def _calculate_occasion_score(self, outfit, occasion):
        """Calculate how well outfit matches the occasion."""
        if not occasion:
            return 0.7
        
        matching_items = sum(1 for item in outfit 
                           if item.occasion == occasion or not item.occasion)
        return matching_items / len(outfit) if outfit else 0.5
    
    def _calculate_style_score(self, outfit, user):
        """Calculate style preference match score."""
        preferences = user.get_style_preferences()
        if not preferences:
            return 0.7
        
        # Simple scoring based on preferred colors
        preferred_colors = preferences.get('preferred_colors', [])
        if preferred_colors:
            matching_colors = sum(1 for item in outfit 
                                if item.color in preferred_colors)
            return 0.5 + (matching_colors / len(outfit)) * 0.5 if outfit else 0.5
        
        return 0.7
    
    def _get_confidence_label(self, score):
        """Convert score to confidence label."""
        if score >= 0.85:
            return 'Excellent'
        elif score >= 0.70:
            return 'Very Good'
        elif score >= 0.55:
            return 'Good'
        elif score >= 0.40:
            return 'Fair'
        else:
            return 'Basic'
    
    def _suggest_missing_items(self, wardrobe_by_category, weather_rule, occasion):
        """Suggest items that would improve the wardrobe."""
        suggestions = []
        
        # Check for missing essential categories
        essential_categories = ['tops', 'bottoms', 'footwear']
        for category in essential_categories:
            if category not in wardrobe_by_category or not wardrobe_by_category[category]:
                suggestions.append({
                    'category': category,
                    'reason': f'Missing essential {category} items',
                    'priority': 'high'
                })
        
        # Check weather-specific recommendations
        if 'required_categories' in weather_rule:
            for category in weather_rule['required_categories']:
                if category not in wardrobe_by_category:
                    suggestions.append({
                        'category': category,
                        'reason': f'Recommended for current weather',
                        'priority': 'medium'
                    })
        
        # Check for color variety
        all_colors = set()
        for items in wardrobe_by_category.values():
            for item in items:
                all_colors.add(item.color)
        
        if len(all_colors) < 3:
            suggestions.append({
                'category': 'any',
                'reason': 'Add more color variety to your wardrobe',
                'priority': 'low'
            })
        
        return suggestions[:3]  # Limit suggestions
    
    def get_quick_outfit(self, user, weather_data=None):
        """Get a single quick outfit recommendation."""
        result = self.generate_outfits(user, weather_data, count=1)
        if result['success'] and result['outfits']:
            return result['outfits'][0]
        return None
    
    def analyze_wardrobe(self, user):
        """Analyze user's wardrobe and provide insights."""
        wardrobe = user.clothing_items.all()
        
        if not wardrobe:
            return {
                'total_items': 0,
                'category_breakdown': {},
                'color_distribution': {},
                'most_worn': None,
                'least_worn': None,
                'suggestions': ['Start adding items to your wardrobe!']
            }
        
        # Category breakdown with percentages
        category_breakdown = {}
        category_count = defaultdict(int)
        color_count = defaultdict(int)
        
        for item in wardrobe:
            category_count[item.category] += 1
            color_count[item.color] += 1
            
        for cat, count in category_count.items():
            category_breakdown[cat] = {
                'count': count,
                'percentage': round((count / len(wardrobe)) * 100)
            }
        
        # Most/least worn
        sorted_by_wear = sorted(wardrobe, key=lambda x: x.wear_count, reverse=True)
        most_worn = sorted_by_wear[0] if sorted_by_wear else None
        least_worn = sorted_by_wear[-1] if sorted_by_wear else None
        
        # Generate insights
        insights = []
        
        if len(wardrobe) < 10:
            insights.append('Your wardrobe is minimal. Consider adding more versatile pieces.')
        
        if 'outerwear' not in category_count:
            insights.append('Consider adding a jacket or coat for layering.')
        
        if len(color_count) < 4:
            insights.append('Add more color variety for better outfit combinations.')
        
        return {
            'total_items': len(wardrobe),
            'category_breakdown': category_breakdown,
            'color_distribution': dict(color_count),
            'most_worn': most_worn.to_dict() if most_worn else None,
            'least_worn': least_worn.to_dict() if least_worn else None,
            'suggestions': insights
        }


# Singleton instance
ai_engine = AIRecommendationEngine()
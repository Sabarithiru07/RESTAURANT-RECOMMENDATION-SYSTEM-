import numpy as np
from .models import Restaurant, Review
from .sentiment_analyzer import SentimentAnalyzer


class ContentBasedRecommender:
    """Content-based filtering recommender combining sentiment + ratings + preferences"""

    def __init__(self):
        self.analyzer = SentimentAnalyzer()

    def get_recommendations(self, preferences=None, limit=9):
        """Get ranked restaurant recommendations based on user preferences"""
        restaurants = Restaurant.objects.all()

        if preferences:
            cuisines = preferences.get('cuisines', [])
            if cuisines:
                restaurants = restaurants.filter(cuisine__in=cuisines)

            price_min = preferences.get('price_min', 1)
            price_max = preferences.get('price_max', 4)
            restaurants = restaurants.filter(price_range__gte=price_min, price_range__lte=price_max)

            min_rating = preferences.get('min_rating', 0)
            if min_rating > 0:
                restaurants = restaurants.filter(avg_rating__gte=min_rating)

        scored = []
        for restaurant in restaurants:
            score = self._compute_score(restaurant, preferences)
            scored.append((restaurant, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return [r for r, _ in scored[:limit]]

    def _compute_score(self, restaurant, preferences=None):
        """Weighted composite score: sentiment + rating + preference match"""
        # Normalize rating to 0-1
        rating_score = (restaurant.avg_rating / 5.0) if restaurant.avg_rating else 0

        # Sentiment score normalized to 0-1
        sentiment_score = (restaurant.sentiment_score + 1) / 2

        # Review volume bonus (log scale)
        review_bonus = min(np.log1p(restaurant.total_reviews) / 5.0, 1.0)

        # Base composite
        score = (rating_score * 0.40) + (sentiment_score * 0.40) + (review_bonus * 0.20)

        # Preference match boost
        if preferences:
            preferred_tags = preferences.get('tags', [])
            if preferred_tags:
                restaurant_tags = restaurant.tags.lower().split(',')
                restaurant_tags = [t.strip() for t in restaurant_tags]
                matches = sum(1 for t in preferred_tags if t.lower() in restaurant_tags)
                if matches:
                    score += matches * 0.1

        return round(score, 4)

    def update_restaurant_sentiment(self, restaurant):
        """Recalculate and save sentiment metrics for a restaurant"""
        reviews = Review.objects.filter(restaurant=restaurant)
        texts = [r.text for r in reviews]

        if not texts:
            return

        stats = self.analyzer.batch_analyze(texts)
        restaurant.sentiment_score = stats['avg_score']
        restaurant.positive_pct = stats['positive_pct']
        restaurant.negative_pct = stats['negative_pct']
        restaurant.neutral_pct = stats['neutral_pct']

        ratings = [r.rating for r in reviews]
        restaurant.avg_rating = round(sum(ratings) / len(ratings), 2)
        restaurant.total_reviews = len(ratings)
        restaurant.save()

    def get_sentiment_summary(self, restaurant):
        """Get a text summary of restaurant sentiment"""
        reviews = Review.objects.filter(restaurant=restaurant)
        texts = [r.text for r in reviews]
        return self.analyzer.summarize_reviews(texts)

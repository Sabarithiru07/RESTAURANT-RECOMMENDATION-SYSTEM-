from django.db import models
from django.contrib.auth.models import User


class Restaurant(models.Model):
    CUISINE_CHOICES = [
        ('italian', 'Italian'), ('chinese', 'Chinese'), ('indian', 'Indian'),
        ('mexican', 'Mexican'), ('japanese', 'Japanese'), ('american', 'American'),
        ('thai', 'Thai'), ('mediterranean', 'Mediterranean'), ('french', 'French'),
        ('korean', 'Korean'),
    ]
    PRICE_CHOICES = [(1, '$'), (2, '$$'), (3, '$$$'), (4, '$$$$')]
    STATUS_CHOICES = [('active', 'Active'), ('inactive', 'Inactive'), ('featured', 'Featured')]

    name            = models.CharField(max_length=200)
    cuisine         = models.CharField(max_length=50, choices=CUISINE_CHOICES)
    price_range     = models.IntegerField(choices=PRICE_CHOICES, default=2)
    location        = models.CharField(max_length=200)
    address         = models.TextField(blank=True, default='')
    description     = models.TextField()
    image_url       = models.URLField(blank=True, default='')
    avg_rating      = models.FloatField(default=0.0)
    total_reviews   = models.IntegerField(default=0)
    sentiment_score = models.FloatField(default=0.0)
    positive_pct    = models.FloatField(default=0.0)
    negative_pct    = models.FloatField(default=0.0)
    neutral_pct     = models.FloatField(default=0.0)
    tags            = models.CharField(max_length=500, blank=True, default='')
    phone           = models.CharField(max_length=20, blank=True, default='')
    website         = models.URLField(blank=True, default='')
    opening_hours   = models.CharField(max_length=300, blank=True, default='')
    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')

    # Delivery / CTA platforms
    swiggy_url      = models.URLField(blank=True, default='', verbose_name="Swiggy URL")
    zomato_url      = models.URLField(blank=True, default='', verbose_name="Zomato URL")
    uber_eats_url   = models.URLField(blank=True, default='', verbose_name="Uber Eats URL")
    google_maps_url = models.URLField(blank=True, default='', verbose_name="Google Maps URL")

    class Meta:
        ordering = ['-avg_rating']

    def __str__(self):
        return f"{self.name} ({self.get_cuisine_display()})"

    @property
    def price_symbols(self):
        return '$' * self.price_range

    @property
    def is_featured(self):
        return self.status == 'featured'

    @property
    def has_delivery(self):
        return bool(self.swiggy_url or self.zomato_url or self.uber_eats_url)


class Review(models.Model):
    restaurant      = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='reviews')
    reviewer_name   = models.CharField(max_length=100)
    rating          = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    text            = models.TextField()
    sentiment       = models.CharField(max_length=20, default='neutral')
    sentiment_score = models.FloatField(default=0.0)
    is_verified     = models.BooleanField(default=False)
    is_flagged      = models.BooleanField(default=False)
    date_posted     = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_posted']

    def __str__(self):
        return f"{self.reviewer_name} on {self.restaurant.name} ({self.rating}★)"


class UserPreference(models.Model):
    session_key        = models.CharField(max_length=100)
    preferred_cuisines = models.CharField(max_length=500, blank=True)
    price_range_min    = models.IntegerField(default=1)
    price_range_max    = models.IntegerField(default=4)
    min_rating         = models.FloatField(default=0.0)
    preferred_tags     = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return f"Preferences for session {self.session_key}"

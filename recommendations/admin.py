from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.db.models import Avg
from .models import Restaurant, Review, UserPreference
from .recommender import ContentBasedRecommender
from .sentiment_analyzer import SentimentAnalyzer


# ─────────────────────────────────────────────
#  Inline: Reviews inside Restaurant admin
# ─────────────────────────────────────────────
class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('reviewer_name', 'rating', 'sentiment_badge', 'sentiment_score', 'date_posted', 'is_verified', 'is_flagged')
    fields = ('reviewer_name', 'rating', 'text', 'sentiment_badge', 'sentiment_score', 'is_verified', 'is_flagged', 'date_posted')
    can_delete = True
    show_change_link = True

    def sentiment_badge(self, obj):
        colors = {'positive': '#4ade80', 'negative': '#f87171', 'neutral': '#a78bfa'}
        icons  = {'positive': '😊', 'negative': '😞', 'neutral': '😐'}
        c = colors.get(obj.sentiment, '#ccc')
        i = icons.get(obj.sentiment, '❓')
        return format_html(
            '<span style="background:{}22; color:{}; padding:2px 8px; border-radius:12px; font-size:11px; font-weight:600;">'
            '{} {}</span>', c, c, i, obj.sentiment.title()
        )
    sentiment_badge.short_description = 'Sentiment'


# ─────────────────────────────────────────────
#  Restaurant Admin
# ─────────────────────────────────────────────
@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    inlines = [ReviewInline]

    list_display = [
        'restaurant_name_display', 'cuisine', 'status_badge', 'status',
        'price_display', 'avg_rating_display', 'total_reviews',
        'sentiment_display', 'delivery_links_display', 'location',
    ]
    list_filter  = ['cuisine', 'price_range', 'status']
    search_fields= ['name', 'location', 'tags', 'description']
    list_editable= ['status']
    ordering     = ['-avg_rating']
    list_per_page= 20

    readonly_fields = (
        'avg_rating', 'total_reviews', 'sentiment_score',
        'positive_pct', 'negative_pct', 'neutral_pct',
        'sentiment_visual', 'delivery_preview',
    )

    fieldsets = (
        ('🏪 Basic Info', {
            'fields': ('name', 'cuisine', 'status', 'price_range', 'description', 'image_url'),
        }),
        ('📍 Location & Contact', {
            'fields': ('location', 'address', 'phone', 'website', 'opening_hours', 'google_maps_url'),
        }),
        ('🛵 Delivery & Order Platforms', {
            'fields': ('swiggy_url', 'zomato_url', 'uber_eats_url', 'delivery_preview'),
            'description': 'Add order platform URLs. These appear as CTA buttons for users.',
        }),
        ('🏷️ Tags', {
            'fields': ('tags',),
            'description': 'Comma-separated keywords: cozy, vegan-friendly, rooftop, family',
        }),
        ('📊 Sentiment & Ratings (Auto-calculated)', {
            'fields': ('avg_rating', 'total_reviews', 'sentiment_score', 'positive_pct', 'negative_pct', 'neutral_pct', 'sentiment_visual'),
            'classes': ('collapse',),
        }),
    )

    actions = ['recalculate_sentiment', 'mark_featured', 'mark_active', 'mark_inactive']

    # ── Display helpers ──────────────────────

    def restaurant_name_display(self, obj):
        icons = {'italian':'🍕','chinese':'🥢','indian':'🍛','mexican':'🌮',
                 'japanese':'🍣','american':'🍔','thai':'🍜','mediterranean':'🫒',
                 'french':'🥐','korean':'🍖'}
        icon = icons.get(obj.cuisine, '🍽️')
        featured = ' ⭐' if obj.is_featured else ''
        return format_html('<strong>{} {}</strong>{}<br><small style="color:#999">{}</small>',
                           icon, obj.name, featured, obj.location)
    restaurant_name_display.short_description = 'Restaurant'
    restaurant_name_display.admin_order_field = 'name'

    def status_badge(self, obj):
        colors = {'active': ('#4ade80', '#052e16'), 'inactive': ('#f87171', '#450a0a'), 'featured': ('#f5a623', '#1c0d00')}
        bg, fg = colors.get(obj.status, ('#ccc', '#000'))
        return format_html('<span style="background:{}; color:{}; padding:2px 10px; border-radius:12px; font-size:11px; font-weight:700;">{}</span>',
                           bg + '22', bg, obj.status.upper())
    status_badge.short_description = 'Status'

    def price_display(self, obj):
        filled = '<span style="color:#f5a623">$</span>' * obj.price_range
        empty  = '<span style="color:#333">$</span>' * (4 - obj.price_range)
        return format_html(filled + empty)
    price_display.short_description = 'Price'

    def avg_rating_display(self, obj):
        if not obj.avg_rating:
            return format_html('<span style="color:#555">—</span>')
        stars = '★' * int(obj.avg_rating) + '☆' * (5 - int(obj.avg_rating))
        return format_html('<span style="color:#f5a623; font-weight:700;">{}</span> <span style="color:#999; font-size:11px;">({})</span>',
                           obj.avg_rating, stars)
    avg_rating_display.short_description = 'Rating'
    avg_rating_display.admin_order_field = 'avg_rating'

    def sentiment_display(self, obj):
        score = obj.sentiment_score
        if score > 0.3:
            color, label = '#4ade80', '😊 Positive'
        elif score < -0.1:
            color, label = '#f87171', '😞 Negative'
        else:
            color, label = '#a78bfa', '😐 Neutral'
        bar_w = int(min(abs(score) * 80, 80))
        return format_html(
            '<div style="min-width:110px">'
            '<span style="color:{}; font-size:11px; font-weight:600;">{}</span><br>'
            '<div style="background:#1e1e24; height:4px; border-radius:2px; margin-top:3px; width:80px;">'
            '<div style="background:{}; height:4px; width:{}px; border-radius:2px;"></div></div>'
            '</div>', color, label, color, bar_w)
    sentiment_display.short_description = 'Sentiment'
    sentiment_display.admin_order_field = 'sentiment_score'

    def delivery_links_display(self, obj):
        icons = []
        if obj.swiggy_url:
            icons.append(format_html('<a href="{}" target="_blank" title="Swiggy" style="text-decoration:none; margin-right:4px;">🟠</a>', obj.swiggy_url))
        if obj.zomato_url:
            icons.append(format_html('<a href="{}" target="_blank" title="Zomato" style="text-decoration:none; margin-right:4px;">🔴</a>', obj.zomato_url))
        if obj.uber_eats_url:
            icons.append(format_html('<a href="{}" target="_blank" title="Uber Eats" style="text-decoration:none; margin-right:4px;">🖤</a>', obj.uber_eats_url))
        if not icons:
            return format_html('<span style="color:#555; font-size:11px;">No delivery</span>')
        return mark_safe(''.join(str(i) for i in icons))
    delivery_links_display.short_description = 'Delivery'

    def sentiment_visual(self, obj):
        pos, neu, neg = obj.positive_pct, obj.neutral_pct, obj.negative_pct
        return format_html(
            '<div style="width:100%; max-width:400px;">'
            '<div style="display:flex; height:10px; border-radius:5px; overflow:hidden; gap:2px; margin-bottom:8px;">'
            '<div style="width:{}%; background:#4ade80; border-radius:3px;"></div>'
            '<div style="width:{}%; background:#a78bfa; border-radius:3px;"></div>'
            '<div style="width:{}%; background:#f87171; border-radius:3px;"></div>'
            '</div>'
            '<span style="font-size:11px; color:#4ade80;">●</span> {}% Positive &nbsp;'
            '<span style="font-size:11px; color:#a78bfa;">●</span> {}% Neutral &nbsp;'
            '<span style="font-size:11px; color:#f87171;">●</span> {}% Negative'
            '</div>', pos, neu, neg,
            round(pos, 1), round(neu, 1), round(neg, 1))
    sentiment_visual.short_description = 'Sentiment Breakdown'

    def delivery_preview(self, obj):
        html = '<div style="display:flex; flex-wrap:wrap; gap:8px; margin-top:4px;">'
        if obj.swiggy_url:
            html += f'<a href="{obj.swiggy_url}" target="_blank" style="background:#ff6900; color:#fff; padding:6px 14px; border-radius:8px; font-size:12px; font-weight:600; text-decoration:none;">🛵 Order on Swiggy</a>'
        if obj.zomato_url:
            html += f'<a href="{obj.zomato_url}" target="_blank" style="background:#e23744; color:#fff; padding:6px 14px; border-radius:8px; font-size:12px; font-weight:600; text-decoration:none;">🍽️ Order on Zomato</a>'
        if obj.uber_eats_url:
            html += f'<a href="{obj.uber_eats_url}" target="_blank" style="background:#06c167; color:#fff; padding:6px 14px; border-radius:8px; font-size:12px; font-weight:600; text-decoration:none;">🚗 Order on Uber Eats</a>'
        if not (obj.swiggy_url or obj.zomato_url or obj.uber_eats_url):
            html += '<span style="color:#777; font-size:12px;">No delivery platforms configured yet.</span>'
        html += '</div>'
        return mark_safe(html)
    delivery_preview.short_description = 'Button Preview'

    # ── Bulk Actions ─────────────────────────

    def recalculate_sentiment(self, request, queryset):
        rec = ContentBasedRecommender()
        for r in queryset:
            rec.update_restaurant_sentiment(r)
        self.message_user(request, f'✅ Recalculated sentiment for {queryset.count()} restaurant(s).')
    recalculate_sentiment.short_description = '🧠 Recalculate NLP sentiment'

    def mark_featured(self, request, queryset):
        queryset.update(status='featured')
        self.message_user(request, f'⭐ Marked {queryset.count()} restaurant(s) as Featured.')
    mark_featured.short_description = '⭐ Mark as Featured'

    def mark_active(self, request, queryset):
        queryset.update(status='active')
        self.message_user(request, f'✅ Marked {queryset.count()} restaurant(s) as Active.')
    mark_active.short_description = '✅ Mark as Active'

    def mark_inactive(self, request, queryset):
        queryset.update(status='inactive')
        self.message_user(request, f'❌ Marked {queryset.count()} restaurant(s) as Inactive.')
    mark_inactive.short_description = '❌ Mark as Inactive'


# ─────────────────────────────────────────────
#  Review Admin
# ─────────────────────────────────────────────
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ['reviewer_name', 'restaurant_link', 'rating_stars', 'sentiment_badge', 'score_display', 'is_verified', 'is_flagged', 'date_posted']
    list_filter   = ['sentiment', 'rating', 'is_verified', 'is_flagged']
    search_fields = ['reviewer_name', 'text', 'restaurant__name']
    list_editable = ['is_verified', 'is_flagged']
    ordering      = ['-date_posted']
    readonly_fields = ['sentiment', 'sentiment_score', 'date_posted', 'sentiment_badge', 'score_display']
    list_per_page = 30

    fieldsets = (
        ('Review Details', {
            'fields': ('restaurant', 'reviewer_name', 'rating', 'text'),
        }),
        ('Moderation', {
            'fields': ('is_verified', 'is_flagged'),
        }),
        ('NLP Analysis (read-only)', {
            'fields': ('sentiment', 'sentiment_score', 'date_posted'),
            'classes': ('collapse',),
        }),
    )

    actions = ['verify_reviews', 'flag_reviews', 'reanalyze_sentiment']

    def restaurant_link(self, obj):
        return format_html('<a href="/admin/recommendations/restaurant/{}/change/">{}</a>',
                           obj.restaurant.pk, obj.restaurant.name)
    restaurant_link.short_description = 'Restaurant'

    def rating_stars(self, obj):
        return format_html('<span style="color:#f5a623;">{}</span><span style="color:#333;">{}</span>',
                           '★' * obj.rating, '★' * (5 - obj.rating))
    rating_stars.short_description = 'Rating'
    rating_stars.admin_order_field = 'rating'

    def sentiment_badge(self, obj):
        colors = {'positive': '#4ade80', 'negative': '#f87171', 'neutral': '#a78bfa'}
        icons  = {'positive': '😊', 'negative': '😞', 'neutral': '😐'}
        c = colors.get(obj.sentiment, '#ccc')
        i = icons.get(obj.sentiment, '❓')
        return format_html('<span style="background:{}22; color:{}; padding:2px 8px; border-radius:12px; font-size:11px; font-weight:600;">{} {}</span>',
                           c, c, i, obj.sentiment.title())
    sentiment_badge.short_description = 'Sentiment'

    def score_display(self, obj):
        score = obj.sentiment_score
        color = '#4ade80' if score > 0.1 else '#f87171' if score < -0.1 else '#a78bfa'
        return format_html('<span style="color:{}; font-weight:700;">{:+.3f}</span>', color, score)
    score_display.short_description = 'Score'

    def verify_reviews(self, request, queryset):
        queryset.update(is_verified=True)
        self.message_user(request, f'✅ Verified {queryset.count()} reviews.')
    verify_reviews.short_description = '✅ Mark as Verified'

    def flag_reviews(self, request, queryset):
        queryset.update(is_flagged=True)
        self.message_user(request, f'🚩 Flagged {queryset.count()} reviews.')
    flag_reviews.short_description = '🚩 Flag for review'

    def reanalyze_sentiment(self, request, queryset):
        sa = SentimentAnalyzer()
        rec = ContentBasedRecommender()
        restaurants_to_update = set()
        for review in queryset:
            result = sa.analyze(review.text)
            review.sentiment = result['sentiment']
            review.sentiment_score = result['score']
            review.save()
            restaurants_to_update.add(review.restaurant)
        for r in restaurants_to_update:
            rec.update_restaurant_sentiment(r)
        self.message_user(request, f'🧠 Re-analyzed {queryset.count()} reviews and updated {len(restaurants_to_update)} restaurants.')
    reanalyze_sentiment.short_description = '🧠 Re-analyze NLP sentiment'


# ─────────────────────────────────────────────
#  Custom Admin Site Branding
# ─────────────────────────────────────────────
admin.site.site_header  = '🍽️ TasteSense Admin'
admin.site.site_title   = 'TasteSense'
admin.site.index_title  = 'Restaurant Management Dashboard'

import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count, Q
from .models import Restaurant, Review, UserPreference
from .recommender import ContentBasedRecommender
from .sentiment_analyzer import SentimentAnalyzer

recommender = ContentBasedRecommender()
analyzer = SentimentAnalyzer()

# ─────────────────────────────────────────────
#  USER-FACING VIEWS
# ─────────────────────────────────────────────

def index(request):
    cuisines = Restaurant.CUISINE_CHOICES
    context = {
        'cuisines': cuisines,
        'total_restaurants': Restaurant.objects.filter(status__in=['active','featured']).count(),
        'total_reviews': Review.objects.count(),
    }
    return render(request, 'recommendations/index.html', context)


def get_recommendations(request):
    preferences = {
        'cuisines': request.GET.getlist('cuisines'),
        'price_min': int(request.GET.get('price_min', 1)),
        'price_max': int(request.GET.get('price_max', 4)),
        'min_rating': float(request.GET.get('min_rating', 0)),
        'tags': request.GET.getlist('tags'),
    }
    restaurants = recommender.get_recommendations(preferences, limit=9)
    data = []
    for r in restaurants:
        summary = recommender.get_sentiment_summary(r)
        data.append({
            'id': r.id,
            'name': r.name,
            'cuisine': r.get_cuisine_display(),
            'cuisine_key': r.cuisine,
            'price_range': '$' * r.price_range,
            'location': r.location,
            'description': r.description,
            'avg_rating': r.avg_rating,
            'total_reviews': r.total_reviews,
            'sentiment_score': r.sentiment_score,
            'positive_pct': r.positive_pct,
            'negative_pct': r.negative_pct,
            'neutral_pct': r.neutral_pct,
            'tags': r.tags,
            'summary': summary,
            'opening_hours': r.opening_hours,
            'phone': r.phone,
            'is_featured': r.status == 'featured',
            # CTA fields
            'swiggy_url': r.swiggy_url,
            'zomato_url': r.zomato_url,
            'uber_eats_url': r.uber_eats_url,
            'google_maps_url': r.google_maps_url,
            'has_delivery': bool(r.swiggy_url or r.zomato_url or r.uber_eats_url),
        })
    return JsonResponse({'restaurants': data, 'count': len(data)})


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    reviews = Review.objects.filter(restaurant=restaurant).order_by('-date_posted')
    summary = recommender.get_sentiment_summary(restaurant)
    top_keywords = analyzer.batch_analyze([r.text for r in reviews]).get('common_keywords', [])
    # Similar restaurants
    similar = Restaurant.objects.filter(
        cuisine=restaurant.cuisine, status__in=['active','featured']
    ).exclude(pk=pk)[:3]
    context = {
        'restaurant': restaurant,
        'reviews': reviews,
        'summary': summary,
        'top_keywords': top_keywords,
        'similar': similar,
    }
    return render(request, 'recommendations/detail.html', context)


@csrf_exempt
@require_POST
def add_review(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    try:
        data = json.loads(request.body)
        text = data.get('text', '').strip()
        rating = int(data.get('rating', 3))
        name = data.get('name', 'Anonymous').strip() or 'Anonymous'
        if not text:
            return JsonResponse({'error': 'Review text is required'}, status=400)
        result = analyzer.analyze(text)
        Review.objects.create(
            restaurant=restaurant, reviewer_name=name, rating=rating,
            text=text, sentiment=result['sentiment'], sentiment_score=result['score']
        )
        recommender.update_restaurant_sentiment(restaurant)
        restaurant.refresh_from_db()
        return JsonResponse({
            'success': True, 'sentiment': result['sentiment'],
            'score': result['score'], 'keywords': result['keywords'],
            'new_avg_rating': restaurant.avg_rating, 'new_total': restaurant.total_reviews,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_POST
def analyze_text(request):
    try:
        data = json.loads(request.body)
        text = data.get('text', '')
        if not text:
            return JsonResponse({'error': 'No text provided'}, status=400)
        return JsonResponse(analyzer.analyze(text))
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def analytics_dashboard(request):
    restaurants = Restaurant.objects.all()
    reviews = Review.objects.all()
    cuisine_stats = {}
    for key, label in Restaurant.CUISINE_CHOICES:
        rests = restaurants.filter(cuisine=key)
        if rests.exists():
            revs = Review.objects.filter(restaurant__in=rests)
            cuisine_stats[label] = {
                'count': rests.count(),
                'avg_rating': round(rests.aggregate(a=Avg('avg_rating'))['a'] or 0, 2),
                'avg_sentiment': round(rests.aggregate(a=Avg('sentiment_score'))['a'] or 0, 3),
                'review_count': revs.count(),
                'positive': revs.filter(sentiment='positive').count(),
                'negative': revs.filter(sentiment='negative').count(),
                'neutral': revs.filter(sentiment='neutral').count(),
            }
    total = reviews.count() or 1
    total_pos = reviews.filter(sentiment='positive').count()
    total_neg = reviews.filter(sentiment='negative').count()
    total_neu = reviews.filter(sentiment='neutral').count()
    context = {
        'cuisine_stats': cuisine_stats,
        'total_restaurants': restaurants.count(),
        'total_reviews': reviews.count(),
        'overall_positive_pct': round(total_pos / total * 100, 1),
        'overall_negative_pct': round(total_neg / total * 100, 1),
        'overall_neutral_pct': round(total_neu / total * 100, 1),
        'avg_rating_all': round(restaurants.aggregate(a=Avg('avg_rating'))['a'] or 0, 2),
        'avg_sentiment_all': round(restaurants.aggregate(a=Avg('sentiment_score'))['a'] or 0, 3),
        'top_rated': restaurants.order_by('-avg_rating')[:5],
        'top_sentiment': restaurants.order_by('-sentiment_score')[:5],
        'most_reviewed': restaurants.order_by('-total_reviews')[:5],
        'lowest_sentiment': restaurants.order_by('sentiment_score')[:3],
    }
    return render(request, 'recommendations/analytics.html', context)


def compare_restaurants(request):
    restaurants = Restaurant.objects.all().order_by('name')
    r1_id = request.GET.get('r1')
    r2_id = request.GET.get('r2')
    r1 = Restaurant.objects.filter(pk=r1_id).first() if r1_id else None
    r2 = Restaurant.objects.filter(pk=r2_id).first() if r2_id else None

    def build(r):
        if not r: return None
        revs = Review.objects.filter(restaurant=r)
        return {
            'restaurant': r,
            'reviews': revs.order_by('-date_posted')[:4],
            'keywords': analyzer.batch_analyze([rv.text for rv in revs]).get('common_keywords', []),
            'summary': recommender.get_sentiment_summary(r),
        }

    context = {
        'restaurants': restaurants,
        'r1_data': build(r1), 'r2_data': build(r2),
        'selected_r1': r1_id, 'selected_r2': r2_id,
    }
    return render(request, 'recommendations/compare.html', context)


# ─────────────────────────────────────────────
#  ADMIN AUTH
# ─────────────────────────────────────────────

def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        messages.error(request, 'Invalid credentials or insufficient permissions.')
    return render(request, 'recommendations/admin/login.html')


def admin_logout(request):
    logout(request)
    return redirect('admin_login')


# ─────────────────────────────────────────────
#  ADMIN PANEL VIEWS  (staff only)
# ─────────────────────────────────────────────

def _require_staff(view_fn):
    """Simple decorator: redirect to login if not staff."""
    from functools import wraps
    @wraps(view_fn)
    def wrapper(request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.is_staff):
            return redirect('admin_login')
        return view_fn(request, *args, **kwargs)
    return wrapper


@_require_staff
def admin_dashboard(request):
    restaurants = Restaurant.objects.all()
    reviews = Review.objects.all()
    total = reviews.count() or 1
    context = {
        'total_restaurants': restaurants.count(),
        'active_restaurants': restaurants.filter(status='active').count(),
        'featured_restaurants': restaurants.filter(status='featured').count(),
        'total_reviews': reviews.count(),
        'positive_reviews': reviews.filter(sentiment='positive').count(),
        'negative_reviews': reviews.filter(sentiment='negative').count(),
        'flagged_reviews': reviews.filter(is_flagged=True).count(),
        'avg_rating': round(restaurants.aggregate(a=Avg('avg_rating'))['a'] or 0, 2),
        'recent_restaurants': restaurants.order_by('-id')[:5],
        'recent_reviews': reviews.order_by('-date_posted')[:6],
        'top_restaurants': restaurants.order_by('-sentiment_score')[:5],
    }
    return render(request, 'recommendations/admin/dashboard.html', context)


@_require_staff
def admin_restaurant_list(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    cuisine = request.GET.get('cuisine', '')
    qs = Restaurant.objects.all()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(location__icontains=q))
    if status:
        qs = qs.filter(status=status)
    if cuisine:
        qs = qs.filter(cuisine=cuisine)
    context = {
        'restaurants': qs.order_by('-id'),
        'q': q, 'status': status, 'cuisine': cuisine,
        'cuisines': Restaurant.CUISINE_CHOICES,
        'statuses': Restaurant.STATUS_CHOICES,
    }
    return render(request, 'recommendations/admin/restaurant_list.html', context)


def _save_restaurant(request, restaurant=None):
    """Shared logic for add/edit restaurant form."""
    is_edit = restaurant is not None
    if request.method == 'POST':
        fields = [
            'name','cuisine','price_range','location','address','description',
            'phone','website','opening_hours','tags','status',
            'swiggy_url','zomato_url','uber_eats_url','google_maps_url','image_url',
        ]
        data = {f: request.POST.get(f, '').strip() for f in fields}
        data['price_range'] = int(data.get('price_range') or 2)
        if not data['name'] or not data['cuisine']:
            messages.error(request, 'Name and Cuisine are required.')
        else:
            if not is_edit:
                restaurant = Restaurant()
            for k, v in data.items():
                setattr(restaurant, k, v)
            restaurant.save()
            # Recalculate sentiment if editing
            if is_edit:
                recommender.update_restaurant_sentiment(restaurant)
            action = 'updated' if is_edit else 'added'
            messages.success(request, f'"{restaurant.name}" has been {action} successfully.')
            return redirect('admin_restaurant_list')
    return None


@_require_staff
def admin_restaurant_add(request):
    result = _save_restaurant(request)
    if result: return result
    context = {
        'cuisines': Restaurant.CUISINE_CHOICES,
        'statuses': Restaurant.STATUS_CHOICES,
        'price_choices': Restaurant.PRICE_CHOICES,
        'is_edit': False,
    }
    return render(request, 'recommendations/admin/restaurant_form.html', context)


@_require_staff
def admin_restaurant_edit(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    result = _save_restaurant(request, restaurant)
    if result: return result
    context = {
        'restaurant': restaurant,
        'cuisines': Restaurant.CUISINE_CHOICES,
        'statuses': Restaurant.STATUS_CHOICES,
        'price_choices': Restaurant.PRICE_CHOICES,
        'is_edit': True,
        'reviews': Review.objects.filter(restaurant=restaurant).order_by('-date_posted')[:10],
    }
    return render(request, 'recommendations/admin/restaurant_form.html', context)


@_require_staff
@require_POST
def admin_restaurant_delete(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    name = restaurant.name
    restaurant.delete()
    messages.success(request, f'"{name}" has been deleted.')
    return redirect('admin_restaurant_list')


@_require_staff
def admin_reviews(request):
    q = request.GET.get('q', '').strip()
    sentiment = request.GET.get('sentiment', '')
    flagged = request.GET.get('flagged', '')
    qs = Review.objects.select_related('restaurant').all()
    if q:
        qs = qs.filter(Q(reviewer_name__icontains=q) | Q(text__icontains=q) | Q(restaurant__name__icontains=q))
    if sentiment:
        qs = qs.filter(sentiment=sentiment)
    if flagged == '1':
        qs = qs.filter(is_flagged=True)
    context = {
        'reviews': qs.order_by('-date_posted'),
        'q': q, 'sentiment': sentiment, 'flagged': flagged,
        'total': qs.count(),
        'flagged_count': Review.objects.filter(is_flagged=True).count(),
    }
    return render(request, 'recommendations/admin/reviews.html', context)


@_require_staff
@require_POST
def admin_review_action(request, pk):
    review = get_object_or_404(Review, pk=pk)
    action = request.POST.get('action')
    if action == 'delete':
        rest = review.restaurant
        review.delete()
        recommender.update_restaurant_sentiment(rest)
        messages.success(request, 'Review deleted and sentiment scores updated.')
    elif action == 'flag':
        review.is_flagged = not review.is_flagged
        review.save()
        status = 'flagged' if review.is_flagged else 'unflagged'
        messages.success(request, f'Review {status}.')
    elif action == 'verify':
        review.is_verified = not review.is_verified
        review.save()
    return redirect(request.META.get('HTTP_REFERER', 'admin_reviews'))


@_require_staff
def admin_restaurant_toggle_status(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    new = request.POST.get('status', 'active')
    restaurant.status = new
    restaurant.save()
    return JsonResponse({'success': True, 'status': new})

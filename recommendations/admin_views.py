import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Avg, Count, Q
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from .models import Restaurant, Review
from .recommender import ContentBasedRecommender
from .sentiment_analyzer import SentimentAnalyzer

rec = ContentBasedRecommender()
sa = SentimentAnalyzer()

def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)

def admin_login(request):
    if request.user.is_authenticated and is_admin(request.user):
        return redirect('admin_dashboard')
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user and is_admin(user):
            login(request, user)
            return redirect('admin_dashboard')
        error = 'Invalid credentials or insufficient permissions.'
    return render(request, 'admin_panel/login.html', {'error': error})

def admin_logout(request):
    logout(request)
    return redirect('admin_login')

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
def admin_dashboard(request):
    restaurants = Restaurant.objects.all()
    reviews = Review.objects.all()
    total = reviews.count() or 1
    context = {
        'total_restaurants': restaurants.count(),
        'total_reviews': reviews.count(),
        'featured_count': restaurants.filter(status='featured').count(),
        'active_count': restaurants.filter(status='active').count(),
        'inactive_count': restaurants.filter(status='inactive').count(),
        'positive_pct': round(reviews.filter(sentiment='positive').count() / total * 100, 1),
        'negative_pct': round(reviews.filter(sentiment='negative').count() / total * 100, 1),
        'avg_rating': round(restaurants.aggregate(a=Avg('avg_rating'))['a'] or 0, 2),
        'recent_reviews': reviews.order_by('-date_posted')[:6],
        'top_restaurants': restaurants.order_by('-sentiment_score')[:5],
        'flagged_reviews': reviews.filter(is_flagged=True).count(),
    }
    return render(request, 'admin_panel/dashboard.html', context)

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
def admin_restaurants(request):
    q = request.GET.get('q', '')
    cuisine = request.GET.get('cuisine', '')
    status = request.GET.get('status', '')
    qs = Restaurant.objects.all()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(location__icontains=q) | Q(tags__icontains=q))
    if cuisine:
        qs = qs.filter(cuisine=cuisine)
    if status:
        qs = qs.filter(status=status)
    qs = qs.order_by('-created_at')
    return render(request, 'admin_panel/restaurants.html', {
        'restaurants': qs, 'cuisines': Restaurant.CUISINE_CHOICES,
        'q': q, 'cuisine': cuisine, 'status': status,
        'total': qs.count(),
    })

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
def admin_restaurant_add(request):
    if request.method == 'POST':
        try:
            r = Restaurant.objects.create(
                name=request.POST['name'].strip(),
                cuisine=request.POST['cuisine'],
                price_range=int(request.POST.get('price_range', 2)),
                location=request.POST.get('location', '').strip(),
                address=request.POST.get('address', '').strip(),
                description=request.POST.get('description', '').strip(),
                image_url=request.POST.get('image_url', '').strip(),
                phone=request.POST.get('phone', '').strip(),
                opening_hours=request.POST.get('opening_hours', '').strip(),
                website=request.POST.get('website', '').strip(),
                tags=request.POST.get('tags', '').strip(),
                status=request.POST.get('status', 'active'),
                swiggy_url=request.POST.get('swiggy_url', '').strip(),
                zomato_url=request.POST.get('zomato_url', '').strip(),
                uber_eats_url=request.POST.get('uber_eats_url', '').strip(),
                google_maps_url=request.POST.get('google_maps_url', '').strip(),
                created_by=request.user,
            )
            messages.success(request, f'Restaurant "{r.name}" added successfully!')
            return redirect('admin_restaurant_edit', pk=r.pk)
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'admin_panel/restaurant_form.html', {
        'cuisines': Restaurant.CUISINE_CHOICES,
        'action': 'Add', 'restaurant': None,
    })

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
def admin_restaurant_edit(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    reviews = Review.objects.filter(restaurant=restaurant).order_by('-date_posted')
    if request.method == 'POST':
        try:
            restaurant.name = request.POST['name'].strip()
            restaurant.cuisine = request.POST['cuisine']
            restaurant.price_range = int(request.POST.get('price_range', 2))
            restaurant.location = request.POST.get('location', '').strip()
            restaurant.address = request.POST.get('address', '').strip()
            restaurant.description = request.POST.get('description', '').strip()
            restaurant.image_url = request.POST.get('image_url', '').strip()
            restaurant.phone = request.POST.get('phone', '').strip()
            restaurant.opening_hours = request.POST.get('opening_hours', '').strip()
            restaurant.website = request.POST.get('website', '').strip()
            restaurant.tags = request.POST.get('tags', '').strip()
            restaurant.status = request.POST.get('status', 'active')
            restaurant.swiggy_url = request.POST.get('swiggy_url', '').strip()
            restaurant.zomato_url = request.POST.get('zomato_url', '').strip()
            restaurant.uber_eats_url = request.POST.get('uber_eats_url', '').strip()
            restaurant.google_maps_url = request.POST.get('google_maps_url', '').strip()
            restaurant.save()
            rec.update_restaurant_sentiment(restaurant)
            messages.success(request, f'"{restaurant.name}" updated successfully!')
            return redirect('admin_restaurant_edit', pk=pk)
        except Exception as e:
            messages.error(request, f'Error: {e}')
    keywords = sa.batch_analyze([r.text for r in reviews]).get('common_keywords', [])
    return render(request, 'admin_panel/restaurant_form.html', {
        'cuisines': Restaurant.CUISINE_CHOICES,
        'action': 'Edit', 'restaurant': restaurant,
        'reviews': reviews, 'keywords': keywords,
    })

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
def admin_restaurant_delete(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if request.method == 'POST':
        name = restaurant.name
        restaurant.delete()
        messages.success(request, f'"{name}" deleted.')
        return redirect('admin_restaurants')
    return render(request, 'admin_panel/confirm_delete.html', {'restaurant': restaurant})

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
def admin_reviews(request):
    q = request.GET.get('q', '')
    sentiment = request.GET.get('sentiment', '')
    flagged = request.GET.get('flagged', '')
    qs = Review.objects.select_related('restaurant').order_by('-date_posted')
    if q:
        qs = qs.filter(Q(reviewer_name__icontains=q) | Q(text__icontains=q) | Q(restaurant__name__icontains=q))
    if sentiment:
        qs = qs.filter(sentiment=sentiment)
    if flagged == '1':
        qs = qs.filter(is_flagged=True)
    return render(request, 'admin_panel/reviews.html', {
        'reviews': qs[:100], 'q': q, 'sentiment': sentiment,
        'total': qs.count(), 'flagged': flagged,
    })

@login_required(login_url='/admin-panel/login/')
@user_passes_test(is_admin, login_url='/admin-panel/login/')
@require_POST
def admin_review_action(request, pk):
    review = get_object_or_404(Review, pk=pk)
    action = request.POST.get('action')
    if action == 'delete':
        rest = review.restaurant
        review.delete()
        rec.update_restaurant_sentiment(rest)
        messages.success(request, 'Review deleted and sentiment recalculated.')
    elif action == 'flag':
        review.is_flagged = not review.is_flagged
        review.save()
        messages.success(request, f'Review {"flagged" if review.is_flagged else "unflagged"}.')
    elif action == 'verify':
        review.is_verified = not review.is_verified
        review.save()
        messages.success(request, f'Review {"verified" if review.is_verified else "unverified"}.')
    return redirect(request.META.get('HTTP_REFERER', 'admin_reviews'))

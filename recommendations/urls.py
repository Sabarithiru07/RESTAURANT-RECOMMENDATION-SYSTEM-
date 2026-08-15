from django.urls import path
from . import views

urlpatterns = [
    # ── User-facing ──────────────────────────────────
    path('', views.index, name='index'),
    path('recommendations/', views.get_recommendations, name='get_recommendations'),
    path('restaurant/<int:pk>/', views.restaurant_detail, name='restaurant_detail'),
    path('restaurant/<int:pk>/review/', views.add_review, name='add_review'),
    path('analyze/', views.analyze_text, name='analyze_text'),
    path('analytics/', views.analytics_dashboard, name='analytics'),
    path('compare/', views.compare_restaurants, name='compare'),

    # ── Admin auth ────────────────────────────────────
    path('manage/login/', views.admin_login, name='admin_login'),
    path('manage/logout/', views.admin_logout, name='admin_logout'),

    # ── Admin panel ───────────────────────────────────
    path('manage/', views.admin_dashboard, name='admin_dashboard'),
    path('manage/restaurants/', views.admin_restaurant_list, name='admin_restaurant_list'),
    path('manage/restaurants/add/', views.admin_restaurant_add, name='admin_restaurant_add'),
    path('manage/restaurants/<int:pk>/edit/', views.admin_restaurant_edit, name='admin_restaurant_edit'),
    path('manage/restaurants/<int:pk>/delete/', views.admin_restaurant_delete, name='admin_restaurant_delete'),
    path('manage/restaurants/<int:pk>/status/', views.admin_restaurant_toggle_status, name='admin_restaurant_toggle_status'),
    path('manage/reviews/', views.admin_reviews, name='admin_reviews'),
    path('manage/reviews/<int:pk>/action/', views.admin_review_action, name='admin_review_action'),
]

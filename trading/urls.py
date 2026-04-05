from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('transactions/', views.transaction_history, name='transactions'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('buy/<str:symbol>/', views.buy_stock, name='buy_stock'),
    path('sell/<str:symbol>/', views.sell_stock, name='sell_stock'),
    path('watchlist/add/<str:symbol>/', views.add_to_watchlist, name='add_watchlist'),
    path('watchlist/remove/<str:symbol>/', views.remove_from_watchlist, name='remove_watchlist'),
    path('stocks/', views.stock_list, name='stock_list'),
]
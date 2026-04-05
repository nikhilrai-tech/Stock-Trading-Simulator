# trading/admin.py
from django.contrib import admin
from .models import Stock, Portfolio, Holding, Transaction, Watchlist

admin.site.register(Stock)
admin.site.register(Portfolio)
admin.site.register(Holding)
admin.site.register(Transaction)
admin.site.register(Watchlist)
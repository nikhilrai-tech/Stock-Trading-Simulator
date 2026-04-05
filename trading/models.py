from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Stock(models.Model):
    symbol = models.CharField(max_length=20, unique=True)  # e.g. RELIANCE.NS
    name = models.CharField(max_length=100)
    last_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.symbol

class Portfolio(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    cash_balance = models.DecimalField(max_digits=12, decimal_places=2, default=1000000.00)

    @property
    def total_value(self):
        holdings_value = sum(holding.current_value for holding in self.holdings.all())
        return self.cash_balance + holdings_value

class Holding(models.Model):
    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE, related_name='holdings')
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=0)
    avg_buy_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def current_value(self):
        return self.quantity * self.stock.last_price

    @property
    def unrealized_pnl(self):
        return (self.stock.last_price - self.avg_buy_price) * self.quantity

class Transaction(models.Model):
    TYPE_CHOICES = [('BUY', 'Buy'), ('SELL', 'Sell')]
    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE)
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=4, choices=TYPE_CHOICES)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(default=timezone.now)

class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'stock')

class Order(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'), ('COMPLETED', 'Completed'), ('CANCELLED', 'Cancelled')]
    
    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE)
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    order_type = models.CharField(max_length=4, choices=[('BUY', 'Buy'), ('SELL', 'Sell')])
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)  # limit price
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='COMPLETED')
    created_at = models.DateTimeField(auto_now_add=True)

class PriceAlert(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE)
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    alert_type = models.CharField(max_length=10, choices=[('ABOVE', 'Above'), ('BELOW', 'Below')])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
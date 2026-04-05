from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from decimal import Decimal
from .models import Stock, Portfolio, Holding, Transaction
from .utils import get_stock_price

@login_required
def dashboard(request):
    # Yeh important line hai — get_or_create use kar rahe hain
    portfolio, created = Portfolio.objects.get_or_create(
        user=request.user,
        defaults={'cash_balance': Decimal('1000000.00')}
    )
    
    holdings = portfolio.holdings.select_related('stock').all()
    watchlist = Watchlist.objects.filter(user=request.user).select_related('stock')
    stocks = Stock.objects.all()[:15]  # Market stocks

    context = {
        'portfolio': portfolio,
        'holdings': holdings,
        'watchlist': watchlist,
        'stocks': stocks,
        'total_invested': sum(h.avg_buy_price * h.quantity for h in holdings),
    }
    return render(request, 'trading/dashboard.html', context)


@login_required
def buy_stock(request, symbol):
    stock = get_object_or_404(Stock, symbol=symbol)
    portfolio = get_object_or_404(Portfolio, user=request.user)
    
    if request.method == 'POST':
        try:
            quantity = int(request.POST.get('quantity'))
            current_price = get_stock_price(stock.symbol)
            
            if not current_price:
                messages.error(request, "Could not fetch current price!")
                return redirect('dashboard')
            
            total_cost = current_price * quantity
            
            if portfolio.cash_balance < total_cost:
                messages.error(request, "Insufficient balance!")
                return redirect('dashboard')
            
            # Update or Create Holding
            holding, created = Holding.objects.get_or_create(
                portfolio=portfolio,
                stock=stock,
                defaults={'avg_buy_price': current_price, 'quantity': 0}
            )
            
            if not created:
                # Average price calculation
                total_value = (holding.avg_buy_price * holding.quantity) + (current_price * quantity)
                holding.quantity += quantity
                holding.avg_buy_price = total_value / holding.quantity
            else:
                holding.quantity = quantity
                holding.avg_buy_price = current_price
            
            holding.save()
            
            # Deduct cash
            portfolio.cash_balance -= total_cost
            portfolio.save()
            
            # Save Transaction
            Transaction.objects.create(
                portfolio=portfolio,
                stock=stock,
                transaction_type='BUY',
                quantity=quantity,
                price=current_price
            )
            
            messages.success(request, f"Successfully bought {quantity} shares of {stock.symbol} @ ₹{current_price}")
            
        except Exception as e:
            messages.error(request, f"Error: {e}")
    
    return redirect('dashboard')


@login_required
def sell_stock(request, symbol):
    stock = get_object_or_404(Stock, symbol=symbol)
    portfolio = get_object_or_404(Portfolio, user=request.user)
    holding = Holding.objects.filter(portfolio=portfolio, stock=stock).first()
    
    if request.method == 'POST' and holding:
        try:
            quantity = int(request.POST.get('quantity'))
            if quantity > holding.quantity:
                messages.error(request, "Not enough shares!")
                return redirect('dashboard')
            
            current_price = get_stock_price(stock.symbol)
            total_amount = current_price * quantity
            
            # Update Holding
            holding.quantity -= quantity
            if holding.quantity == 0:
                holding.delete()
            else:
                holding.save()
            
            # Add cash
            portfolio.cash_balance += total_amount
            portfolio.save()
            
            # Save Transaction
            Transaction.objects.create(
                portfolio=portfolio,
                stock=stock,
                transaction_type='SELL',
                quantity=quantity,
                price=current_price
            )
            
            messages.success(request, f"Sold {quantity} shares of {stock.symbol} @ ₹{current_price}")
            
        except Exception as e:
            messages.error(request, f"Error: {e}")
    
    return redirect('dashboard')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Stock, Portfolio, Holding, Transaction, Watchlist, Order

@login_required
def dashboard(request):
    portfolio = get_object_or_404(Portfolio, user=request.user)
    holdings = portfolio.holdings.select_related('stock').all()
    watchlist = Watchlist.objects.filter(user=request.user).select_related('stock')
    stocks = Stock.objects.all()[:12]   # top 12 stocks

    context = {
        'portfolio': portfolio,
        'holdings': holdings,
        'watchlist': watchlist,
        'stocks': stocks,
        'total_invested': sum(h.avg_buy_price * h.quantity for h in holdings),
    }
    return render(request, 'trading/dashboard.html', context)


@login_required
def transaction_history(request):
    transactions = Transaction.objects.filter(
        portfolio__user=request.user
    ).select_related('stock').order_by('-timestamp')
    
    # Total amount calculate karne ke liye
    for tx in transactions:
        tx.total_amount = tx.quantity * tx.price   # temporary attribute
    
    return render(request, 'trading/transaction_history.html', {'transactions': transactions})

@login_required
def add_to_watchlist(request, symbol):
    stock = get_object_or_404(Stock, symbol=symbol)
    Watchlist.objects.get_or_create(user=request.user, stock=stock)
    messages.success(request, f"{symbol} added to watchlist")
    return redirect('dashboard')


@login_required
def remove_from_watchlist(request, symbol):
    Watchlist.objects.filter(user=request.user, stock__symbol=symbol).delete()
    messages.success(request, f"{symbol} removed from watchlist")
    return redirect('dashboard')


from django.db.models import F, Sum, Value, DecimalField, ExpressionWrapper
from django.db.models.functions import Coalesce
from decimal import Decimal

@login_required
def leaderboard(request):
    portfolios = Portfolio.objects.annotate(

        holdings_value=Coalesce(
            Sum(
                ExpressionWrapper(
                    F('holdings__quantity') * F('holdings__stock__last_price'),
                    output_field=DecimalField(max_digits=12, decimal_places=2)
                ),
                output_field=DecimalField(max_digits=12, decimal_places=2)
            ),
            Value(Decimal('0.00'))
        ),

        # ✅ renamed
        total_portfolio_value=ExpressionWrapper(
            F('cash_balance') + F('holdings_value'),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        ),

        profit=ExpressionWrapper(
            F('cash_balance') + F('holdings_value') - Value(Decimal('1000000.00')),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )

    ).order_by('-total_portfolio_value')[:10]

    return render(request, 'trading/leaderboard.html', {
        'leaderboard': portfolios
    })

from django.db.models import Q

@login_required
def stock_list(request):
    query = request.GET.get('q', '')
    stocks = Stock.objects.all()
    
    if query:
        stocks = stocks.filter(
            Q(symbol__icontains=query) | 
            Q(name__icontains=query)
        )
    
    context = {'stocks': stocks, 'query': query}
    return render(request, 'trading/stock_list.html', context)

@login_required
def place_order(request, symbol):
    stock = get_object_or_404(Stock, symbol=symbol)
    portfolio = get_object_or_404(Portfolio, user=request.user)
    
    if request.method == 'POST':
        order_type = request.POST.get('order_type')  # BUY or SELL
        quantity = int(request.POST.get('quantity'))
        price = Decimal(request.POST.get('price'))   # Limit price
        is_market = request.POST.get('order_mode') == 'market'
        
        current_price = get_stock_price(stock.symbol)
        
        if is_market:
            price = current_price
        
        # For BUY
        if order_type == 'BUY':
            total = price * quantity
            if portfolio.cash_balance < total:
                messages.error(request, "Insufficient funds!")
                return redirect('dashboard')
        
        # Create Order
        Order.objects.create(
            portfolio=portfolio,
            stock=stock,
            order_type=order_type,
            quantity=quantity,
            price=price,
            status='PENDING' if not is_market else 'COMPLETED'
        )
        
        messages.success(request, f"{order_type} order placed for {quantity} {symbol} @ ₹{price}")
    
    return redirect('dashboard')

@login_required
def set_alert(request, symbol):
    stock = get_object_or_404(Stock, symbol=symbol)
    if request.method == 'POST':
        target = Decimal(request.POST.get('target_price'))
        alert_type = request.POST.get('alert_type')
        PriceAlert.objects.create(
            user=request.user, stock=stock, 
            target_price=target, alert_type=alert_type
        )
        messages.success(request, "Alert set successfully!")
    return redirect('dashboard')
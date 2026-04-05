import yfinance as yf
from decimal import Decimal
from .models import Stock
import logging

logger = logging.getLogger(__name__)

def get_stock_price(symbol: str):
    """Single stock ka current price fetch kare"""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('previousClose')
        
        if price:
            return round(Decimal(price), 2)
        return None
    except Exception as e:
        logger.error(f"Error fetching price for {symbol}: {e}")
        return None


def update_all_stock_prices():
    """Sabhi stocks ka price update kare"""
    stocks = Stock.objects.all()
    updated_count = 0
    
    for stock in stocks:
        price = get_stock_price(stock.symbol)
        if price:
            stock.last_price = price
            stock.save()
            updated_count += 1
    
    logger.info(f"Updated {updated_count} stocks")
    return updated_count
from django.core.management.base import BaseCommand
from trading.models import Stock

class Command(BaseCommand):
    help = 'Seed popular NSE stocks'

    def handle(self, *args, **options):
        stocks = [
            ("RELIANCE.NS", "Reliance Industries"),
            ("TCS.NS", "Tata Consultancy Services"),
            ("HDFCBANK.NS", "HDFC Bank"),
            ("INFY.NS", "Infosys"),
            ("ICICIBANK.NS", "ICICI Bank"),
            ("SBIN.NS", "State Bank of India"),
            ("BHARTIARTL.NS", "Bharti Airtel"),
            ("ITC.NS", "ITC"),
            ("HINDUNILVR.NS", "Hindustan Unilever"),
            ("LT.NS", "Larsen & Toubro"),
            ("AXISBANK.NS", "Axis Bank"),
            ("KOTAKBANK.NS", "Kotak Mahindra Bank"),
        ]

        for symbol, name in stocks:
            stock, created = Stock.objects.get_or_create(
                symbol=symbol,
                defaults={'name': name}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Added {symbol}"))
            else:
                self.stdout.write(f"{symbol} already exists")

        # Pehli baar prices update kar do
        from trading.utils import update_all_stock_prices
        update_all_stock_prices()
        self.stdout.write(self.style.SUCCESS("Stock seeding completed!"))
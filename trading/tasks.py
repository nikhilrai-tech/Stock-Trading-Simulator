from celery import shared_task
from .utils import update_all_stock_prices
import logging

logger = logging.getLogger(__name__)

@shared_task
def update_stock_prices_task():
    """Har minute stocks ke price update karega"""
    try:
        count = update_all_stock_prices()
        logger.info(f"Celery: Successfully updated {count} stocks")
        return count
    except Exception as e:
        logger.error(f"Celery task failed: {e}")
        return 0
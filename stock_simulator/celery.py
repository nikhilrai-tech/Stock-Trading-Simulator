from celery import Celery
from celery.schedules import crontab

app = Celery('stock_simulator')

app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

@app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(60.0, update_stock_prices_task.s(), name='update prices every minute')
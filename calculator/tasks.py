from celery import shared_task
from django.utils import timezone
from .models import Profile

@shared_task
def check_expired_subscriptions():
    expired = Profile.objects.filter(
        subscription_status='paid',
        subscription_end_date__lt=timezone.now()
    )
    expired.update(subscription_status='expired')
    return f'Обновлено {expired.count()} профилей'
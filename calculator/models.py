from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    SUBSCRIPTION_STATUS = (
        ('free', 'Бесплатный'),
        ('paid', 'Платный'),
        ('expired', 'Истёк'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    subscription_status = models.CharField(max_length=10, choices=SUBSCRIPTION_STATUS, default='free')
    subscription_end_date = models.DateTimeField(null=True, blank=True)
    last_payment_id = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.user.email} - {self.subscription_status}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

class Project(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255, verbose_name='Название проекта')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Проект'
        verbose_name_plural = 'Проекты'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

class Client(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='clients')
    name = models.CharField(max_length=255, verbose_name='Название / Имя')
    email = models.EmailField(blank=True, verbose_name='Email')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    address = models.TextField(blank=True, verbose_name='Адрес')
    tax_number = models.CharField(max_length=50, blank=True, verbose_name='ИНН')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    custom_data = models.JSONField(default=dict, blank=True, verbose_name='Дополнительные поля')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

class Calculation(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='calculations')
    date = models.DateTimeField(auto_now_add=True, verbose_name='Дата расчёта')
    revenue = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Доход')
    expenses = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Расходы')
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='Ставка налога, %')
    profit_before_tax = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Прибыль до налога', editable=False)
    tax_amount = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Сумма налога', editable=False)
    profit_after_tax = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Прибыль после налога', editable=False)

    class Meta:
        verbose_name = 'Расчёт'
        verbose_name_plural = 'Расчёты'
        ordering = ['-date']

    def save(self, *args, **kwargs):
        self.profit_before_tax = self.revenue - self.expenses
        self.tax_amount = self.profit_before_tax * self.tax_rate / 100
        self.profit_after_tax = self.profit_before_tax - self.tax_amount
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Расчёт для {self.client.name} от {self.date.strftime('%d.%m.%Y %H:%M')}"
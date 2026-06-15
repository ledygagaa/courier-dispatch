from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from datetime import datetime

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Администратор'),
        ('dispatcher', 'Диспетчер'),
        ('courier', 'Курьер'),
        ('client', 'Клиент'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    phone = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Courier(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='courier_profile')
    vehicle_type = models.CharField(max_length=50, blank=True, verbose_name='Тип транспорта')
    vehicle_number = models.CharField(max_length=20, blank=True, verbose_name='Номер')
    is_available = models.BooleanField(default=True, verbose_name='Доступен')
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0, verbose_name='Рейтинг')
    total_deliveries = models.IntegerField(default=0, verbose_name='Всего доставок')
    
    class Meta:
        verbose_name = 'Курьер'
        verbose_name_plural = 'Курьеры'
    
    def __str__(self):
        return self.user.username

class Client(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    company_name = models.CharField(max_length=200, blank=True, verbose_name='Компания')
    total_orders = models.IntegerField(default=0, verbose_name='Всего заказов')
    
    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
    
    def __str__(self):
        return self.user.username

class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Ожидает'),
        ('assigned', 'Назначен'),
        ('picked_up', 'Забран'),
        ('in_transit', 'В пути'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменен'),
    )
    
    order_number = models.CharField(max_length=20, unique=True, verbose_name='Номер заказа')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='orders', verbose_name='Клиент')
    courier = models.ForeignKey(Courier, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders', verbose_name='Курьер')
    
    pickup_address = models.TextField(verbose_name='Адрес забора')
    pickup_contact = models.CharField(max_length=100, verbose_name='Контакт')
    pickup_phone = models.CharField(max_length=20, verbose_name='Телефон')
    
    delivery_address = models.TextField(verbose_name='Адрес доставки')
    delivery_contact = models.CharField(max_length=100, verbose_name='Контакт')
    delivery_phone = models.CharField(max_length=20, verbose_name='Телефон')
    
    weight = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, verbose_name='Вес (кг)')
    description = models.TextField(blank=True, verbose_name='Описание')
    special_instructions = models.TextField(blank=True, verbose_name='Особые указания')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Стоимость')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлен')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='Завершен')
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.order_number
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            date_str = datetime.now().strftime('%Y%m%d')
            last_order = Order.objects.filter(order_number__startswith=f'ORD{date_str}').order_by('-order_number').first()
            if last_order:
                last_number = int(last_order.order_number[-4:])
                new_number = last_number + 1
            else:
                new_number = 1
            self.order_number = f'ORD{date_str}{new_number:04d}'
        super().save(*args, **kwargs)

class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history', verbose_name='Заказ')
    old_status = models.CharField(max_length=20, null=True, blank=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    comment = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'История статуса'
        verbose_name_plural = 'Истории статусов'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.order.order_number}: {self.old_status} -> {self.new_status}"

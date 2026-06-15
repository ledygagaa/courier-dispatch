from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Courier, Client

User = get_user_model()

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.role == 'courier':
            Courier.objects.create(user=instance)
        elif instance.role == 'client':
            Client.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'courier_profile'):
        instance.courier_profile.save()
    elif hasattr(instance, 'client_profile'):
        instance.client_profile.save()
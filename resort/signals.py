from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Profile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        # This ensures that when 'admin_muriuki' or 'manager_muthiga' 
        # is created, their security profile starts tracking immediately.
        Profile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # This keeps the profile in sync if user details change.
    if hasattr(instance, 'profile'):
        instance.profile.save()
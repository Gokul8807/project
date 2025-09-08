from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models.signals import post_migrate
from django.dispatch import receiver

User = get_user_model()

@receiver(post_migrate)
def create_admin(sender, **kwargs):
    if not User.objects.filter(email=settings.ADMIN_EMAIL).exists():
        User.objects.create_superuser(
            username=settings.ADMIN_NAME,
            email=settings.ADMIN_EMAIL,
            password=settings.ADMIN_PASSWORD
        )
        print("✅ Superuser created:", settings.ADMIN_EMAIL)

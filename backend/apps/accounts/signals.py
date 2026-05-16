from django.contrib.auth import get_user_model
from django.db.models.signals import post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def ensure_default_admin(sender, **kwargs):
    if getattr(sender, "name", None) != "apps.accounts":
        return

    user_model = get_user_model()
    if user_model.objects.filter(username="admin").exists():
        return

    user = user_model.objects.create_user(username="admin", password="password")
    user.is_staff = True
    user.is_superuser = True
    user.save(update_fields=["is_staff", "is_superuser"])


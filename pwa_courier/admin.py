from django.contrib import admin
from django.contrib.auth import get_user_model

from pwa_courier.models import PushSubscription


@admin.register(PushSubscription)
class PushSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "browser", "user", "last_confirmed_at", "created_at")
    readonly_fields = ("user", "browser", "user_agent", "endpoint", "auth", "p256dh", "last_confirmed_at", "created_at")

    def get_search_fields(self, request):
        # A custom user model may have no email field
        user_model = get_user_model()
        fields = {field.name for field in user_model._meta.get_fields()}
        candidates = (user_model.USERNAME_FIELD, getattr(user_model, "EMAIL_FIELD", "email"))
        return [f"user__{name}" for name in dict.fromkeys(candidates) if name in fields]

    def has_add_permission(self, request):
        return False

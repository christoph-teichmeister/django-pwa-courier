from django import forms
from django.utils.timezone import now

from pwa_courier.models import PushSubscription
from pwa_courier.settings import user_wants_push
from pwa_courier.validators import validate_push_endpoint

# send_to() calls them one after another, so one account must not be able to pile up endpoints
MAX_SUBSCRIPTIONS_PER_USER = 20


class PushSubscriptionForm(forms.ModelForm):
    status_type = forms.ChoiceField(choices=[("subscribe", "subscribe"), ("unsubscribe", "unsubscribe")])

    class Meta:
        model = PushSubscription
        fields = ("user", "browser", "user_agent", "endpoint", "auth", "p256dh", "status_type")

    def clean_endpoint(self) -> str:
        endpoint = self.cleaned_data["endpoint"]
        # Unsubscribing only deletes, and must keep working for rows stored before this check existed.
        if self.data.get("status_type") != "unsubscribe":
            validate_push_endpoint(endpoint)
        return endpoint

    def validate_unique(self) -> None:
        # Re-confirming an existing endpoint is the normal case, save_or_delete() upserts.
        pass

    def save_or_delete(self) -> None:
        data = self.cleaned_data
        user, endpoint = data["user"], data["endpoint"]

        if data["status_type"] == "unsubscribe" or not user_wants_push(user):
            PushSubscription.objects.filter(user=user, endpoint=endpoint).delete()
            return

        # Upsert by endpoint: concurrent subscribe requests (Safari fires several) and rotated keys update the row,
        # and a browser that switched accounts moves to the new one.
        PushSubscription.objects.update_or_create(
            endpoint=endpoint,
            defaults={
                "user": user,
                "browser": data["browser"],
                "user_agent": data["user_agent"],
                "auth": data["auth"],
                "p256dh": data["p256dh"],
                "last_confirmed_at": now(),
            },
        )
        own = PushSubscription.objects.filter(user=user)
        newest = list(
            own.order_by("-last_confirmed_at", "-pk").values_list("pk", flat=True)[:MAX_SUBSCRIPTIONS_PER_USER]
        )
        own.exclude(pk__in=newest).delete()

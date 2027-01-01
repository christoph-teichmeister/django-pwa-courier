import json
from http import HTTPStatus

import pytest
from django.test import Client

from pwa_courier.models import PushSubscription

URL = "/push/subscribe/"


def _body(status_type="subscribe", endpoint="https://push.example.com/abc"):
    return json.dumps(
        {
            "status_type": status_type,
            "browser": "safari",
            "user_agent": "iPhone",
            "subscription": {"endpoint": endpoint, "keys": {"auth": "a", "p256dh": "p"}},
        }
    )


def test_anonymous_gets_401(client):
    assert client.post(URL, _body(), content_type="application/json").status_code == HTTPStatus.UNAUTHORIZED


@pytest.mark.django_db
def test_subscribe_creates_and_reconfirms(admin_client, admin_user):
    assert admin_client.post(URL, _body(), content_type="application/json").status_code == HTTPStatus.CREATED
    first = PushSubscription.objects.get(user=admin_user)

    assert admin_client.post(URL, _body(), content_type="application/json").status_code == HTTPStatus.CREATED
    second = PushSubscription.objects.get(user=admin_user)
    assert second.pk == first.pk
    assert second.last_confirmed_at > first.last_confirmed_at


@pytest.mark.django_db
def test_unsubscribe_deletes(admin_client, admin_user):
    admin_client.post(URL, _body(), content_type="application/json")

    response = admin_client.post(URL, _body("unsubscribe"), content_type="application/json")
    assert response.status_code == HTTPStatus.ACCEPTED
    assert not PushSubscription.objects.exists()


@pytest.mark.django_db
def test_user_who_opted_out_is_not_stored(admin_client, settings):
    settings.PWA_USER_WANTS_PUSH = "tests.helpers.never"

    admin_client.post(URL, _body(), content_type="application/json")

    assert not PushSubscription.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize("body", ["not json", "[]", _body("bogus"), _body(endpoint="")])
def test_invalid_input_gets_400(admin_client, body):
    response = admin_client.post(URL, body, content_type="application/json")

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response["Content-Type"] == "application/json"


@pytest.mark.django_db
@pytest.mark.parametrize("body", ['{"subscription": "x"}', '{"subscription": {"keys": 1}}'])
def test_malformed_subscription_gets_400(admin_client, body):
    assert admin_client.post(URL, body, content_type="application/json").status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_internal_endpoint_is_rejected(admin_client):
    response = admin_client.post(URL, _body(endpoint="https://127.0.0.1/x"), content_type="application/json")

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert not PushSubscription.objects.exists()


@pytest.mark.django_db
def test_endpoint_moves_to_the_account_that_confirmed_it_last(client, django_user_model):
    first, second = (django_user_model.objects.create_user(username=name) for name in ("a", "b"))
    for user in (first, second):
        client.force_login(user)
        client.post(URL, _body(), content_type="application/json")

    assert PushSubscription.objects.get().user == second


@pytest.mark.django_db
def test_cannot_unsubscribe_someone_elses_endpoint(client, django_user_model):
    first, second = (django_user_model.objects.create_user(username=name) for name in ("a", "b"))
    client.force_login(first)
    client.post(URL, _body(), content_type="application/json")
    client.force_login(second)
    client.post(URL, _body("unsubscribe"), content_type="application/json")

    assert PushSubscription.objects.get().user == first


@pytest.mark.django_db
def test_csrf_token_is_required(admin_user):
    client = Client(enforce_csrf_checks=True)
    client.force_login(admin_user)

    assert client.post(URL, _body(), content_type="application/json").status_code == HTTPStatus.FORBIDDEN


@pytest.mark.django_db
def test_deeply_nested_json_gets_400(admin_client):
    response = admin_client.post(URL, "[" * 100_000, content_type="application/json")

    assert response.status_code == HTTPStatus.BAD_REQUEST


@pytest.mark.django_db
def test_only_the_newest_subscriptions_are_kept(admin_client, monkeypatch):
    monkeypatch.setattr("pwa_courier.forms.MAX_SUBSCRIPTIONS_PER_USER", 2)

    for number in (1, 2, 3):
        endpoint = f"https://push.example.com/{number}"
        admin_client.post(URL, _body(endpoint=endpoint), content_type="application/json")

    kept = set(PushSubscription.objects.values_list("endpoint", flat=True))
    assert kept == {"https://push.example.com/2", "https://push.example.com/3"}

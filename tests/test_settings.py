import pytest
from django.core.management import call_command

from pwa_courier.settings import get_pwa_icon_version


def test_icon_version_plain_value_or_callable_path(settings):
    settings.PWA_ICON_VERSION = "1.2.3"
    assert get_pwa_icon_version() == "1.2.3"

    settings.PWA_ICON_VERSION = "tests.helpers.icon_version"
    assert get_pwa_icon_version() == "42"


def test_icon_version_keeps_dotted_string_that_is_no_import_path(settings):
    settings.PWA_ICON_VERSION = "1.0.0-beta"
    assert get_pwa_icon_version() == "1.0.0-beta"


@pytest.mark.django_db
def test_no_missing_migrations_with_big_auto_field(settings):
    settings.DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

    call_command("makemigrations", "pwa_courier", check=True, dry_run=True)

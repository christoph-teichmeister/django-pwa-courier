# Changelog

* **0.1.0** (2026-10-16)
  * Web push is hardened against SSRF (public https endpoints only, address pinned at connect time) and needs CSRF;
    an endpoint belongs to one account
  * Web push: `PushSubscription` model, subscribe endpoint, `Notification.send_to()`, staleness check
  * Service worker with default offline cache, push and notificationclick handling, extendable via template blocks
  * `pwa_meta`, `pwa_serviceworker` and `pwa_ios_install_hint` template tags
  * Settings consolidated into `PWA_MANIFEST` and `PWA_WEBPUSH`

* **1.0.0** (2025-01-24)
  * Release as a package at PyPI

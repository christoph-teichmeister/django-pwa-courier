# Changelog

* **Unreleased**
  * Removed the `/handle-protocol/` route and `PWA_WEB_PROTOCOL`, they did nothing
  * At most 20 push subscriptions per user
  * Push endpoints in NAT64 prefixes are checked against the embedded IPv4 address
  * `default_auto_field` set, so no migration is created inside the installed package
  * Lazy translations in `Notification`, admin search without an email field, versioned icons in the precache,
    new subscription after a VAPID key rotation, and other smaller fixes

* **0.1.0** (2026-10-16)
  * Web push is hardened against SSRF (public https endpoints only, address pinned at connect time) and needs CSRF;
    an endpoint belongs to one account
  * Web push: `PushSubscription` model, subscribe endpoint, `Notification.send_to()`, staleness check
  * Service worker with default offline cache, push and notificationclick handling, extendable via template blocks
  * `pwa_meta`, `pwa_serviceworker` and `pwa_ios_install_hint` template tags
  * Settings consolidated into `PWA_MANIFEST` and `PWA_WEBPUSH`

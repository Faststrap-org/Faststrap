# Offline PWA Primitives

Network-resilience components built for M2 Offline PWA workflows (`@beta`):

- `OfflineBanner`: Automatically toggles visibility via `navigator.onLine` and `online`/`offline` window events (`initOfflineBanners` in `faststrap-init.js`).
- `SyncQueueBadge(count, label="pending")`: Pill badge showing queued offline mutations.
- `SyncStatusIndicator(status="synced"|"syncing"|"offline"|"error", last_synced=...)`: Compact status pill.
- `PendingChangesList(items, on_retry_all=..., hx_target=...)`: Queued mutation list with per-item and batch retry actions.

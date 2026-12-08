# Lesson alerts (Web Push)

`worker.js` runs on Cloudflare Workers (free plan). It stores push subscriptions in a KV namespace and, on a daily
cron a few minutes after the lesson task, checks `lessons.json`; when a new lesson number appears it sends a Web Push
alert to every subscriber (Apple's push service on iPhone, FCM on Android/Chrome, etc.). Dead subscriptions (404/410) are removed.

Setup (Cloudflare dashboard):
- KV namespace bound as `SUBS`
- Variable `SITE` = `https://fahad9022.github.io/ChemE-lessons`
- Secrets `VAPID_PUBLIC`, `VAPID_PRIVATE`, `VAPID_SUBJECT` (the private key is never committed)
- Cron trigger every 5 min, 03:00–09:59 UTC (see `wrangler.toml`)

The site reads `src/push.json` (`worker_url`, `vapid_public`). With `worker_url` empty the Notify button is hidden.
`GET /status` on the Worker returns the subscriber count, the last lesson notified, the last send and a `delivery` block.

Delivery confirmation (Dec 2026):
- Each alert carries the lesson number; the site's service worker (`sw.js`) shows it with tag `lesson-NN` and then posts a
  receipt to `POST /ack`. The Worker stores it as `ack:<lesson>:<subscriber>` (kept 60 days).
- Phones with no receipt get the same alert again 20 min after the send and once more 40 min after that (`RETRY_MIN`).
  Re-sends use the same push `Topic` (`lesson-NN`, sent base64url-encoded because Apple rejects anything else) and tag, so a copy still held by the push service is replaced, and a
  late duplicate on the phone replaces the first without sounding twice.
- `delivery` in `/status`: `received` (phones that confirmed), `first_received`, `last_received`, `next_retry`.
  The **Lesson alerts status** action prints it; the daily lesson run reads it once and reports it.
- The site re-sends the phone's subscription to the Worker at most once a day when opened, so a changed push address is
  picked up without turning alerts off and on.

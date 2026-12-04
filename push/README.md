# Lesson alerts (Web Push)

`worker.js` runs on Cloudflare Workers (free plan). It stores push subscriptions in a KV namespace and, on a daily
cron a few minutes after the lesson task, checks `lessons.json`; when a new lesson number appears it sends a Web Push
alert to every subscriber (Apple's push service on iPhone, FCM on Android/Chrome, etc.). Dead subscriptions (404/410) are removed.

Setup (Cloudflare dashboard):
- KV namespace bound as `SUBS`
- Variable `SITE` = `https://fahad9022.github.io/ChemE-lessons`
- Secrets `VAPID_PUBLIC`, `VAPID_PRIVATE`, `VAPID_SUBJECT` (the private key is never committed)
- Cron trigger daily (UTC), shortly after the 06:30 Riyadh lesson run

The site reads `src/push.json` (`worker_url`, `vapid_public`). With `worker_url` empty the Notify button is hidden.
`GET /status` on the Worker returns the subscriber count and last lesson notified.

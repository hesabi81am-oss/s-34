# SENTINEL 8.15.1

نسخهٔ یکپارچهٔ ربات تلگرام و Mini App سنتینل برای استقرار روی Railway. در این نسخه مسیرهای مدیریتی، سیگنال، پشتیبانی، ژورنال و اعلان از رجیستری، دیتابیس و صف‌های مشترک استفاده می‌کنند؛ بنابراین دادهٔ جداگانه و نمایشی برای مینی‌اپ ساخته نمی‌شود.

> این بسته **Release Candidate آمادهٔ استقرار** است. تأیید نهایی Production فقط بعد از اجرای تست زنده با PostgreSQL، Redis، Bot Token و کانال‌های آزمایشی معتبر صادر می‌شود.

## قابلیت‌های کلیدی 8.15.1

- مرکز عملیات پویا برای تمام Actionهای مجاز هر ادمین؛ عملیات بدون رابط اختصاصی نیز از فرم JSON امن رجیستری اجرا می‌شود.
- ارسال سیگنال از مینی‌اپ از طریق همان صف ربات، با رسید تحویل عمومی/VIP، Message ID، Retry، Dead-letter، لغو و ویرایش قبل از انتشار.
- پشتیبانی دوطرفه با متن، تصویر، ویدئو، وویس، صوت و PDF؛ تخصیص مدیر، اولویت/SLA، یادداشت داخلی و رضایت‌سنجی.
- PDF ژورنال متنی، چندصفحه‌ای، قابل جست‌وجو و کم‌مصرف با فیلتر حساب، وضعیت و بازهٔ تاریخ.
- خطاها و وضعیت‌های عملیاتی قابل‌فهم و فارسی؛ جزئیات فنی فقط برای عیب‌یابی مدیر باقی می‌ماند.
- Mini App سریع با بارگذاری تنبل ویدئو و داده‌های سنگین؛ ویدئوی لودینگ و پس‌زمینه حفظ شده‌اند.
- Artifact نهایی Railway بدون Coverage، Cache، دیتابیس محلی، ZIP تو‌در‌تو و فایل‌های توسعهٔ غیرضروری ساخته می‌شود.

## بررسی آفلاین

```bash
python -m pytest -q
python scripts/build_webapp_assets.py
python scripts/staging_smoke.py --offline
python scripts/server_preflight.py
```

در محیطی که `python-telegram-bot` نصب نیست، `tests/conftest.py` فقط برای جمع‌آوری و اجرای منطق غیرشبکه‌ای یک Shim محدود می‌سازد. این Shim وارد Runtime و Docker Image نمی‌شود.

## تأیید زندهٔ Staging

این اسکریپت عمداً از متغیرهای Production استفاده نمی‌کند و فقط با متغیرهای `TEST_*` اجرا می‌شود:

```bash
export TEST_DATABASE_URL='postgresql://...'
export TEST_REDIS_URL='redis://...'
export TEST_BOT_TOKEN='...'
export TEST_PUBLIC_CHANNEL_ID='-100...'
export TEST_PRIVATE_CHANNEL_ID='-100...'
python scripts/live_staging_attestation.py
```

در نبود این متغیرها، نتیجه `NOT_ATTESTED` است و هیچ ادعای تست زنده ثبت نمی‌شود.

## ساخت Docker

```bash
docker build --no-cache -t sentinel:8.15.1 .
docker build --no-cache -f Dockerfile.quality -t sentinel-quality:8.15.1 .
```

`Dockerfile` فقط Runtime را می‌سازد. `Dockerfile.quality` تست، Coverage، بررسی امنیت، JavaScript و Release Gate را اجرا می‌کند.

## Railway

1. PostgreSQL و Redis را به همان سرویس فعلی متصل نگه دارید.
2. برای فایل‌های رسید، قالب سیگنال و ضمیمه‌های پشتیبانی Volume پایدار یا S3/R2 خصوصی داشته باشید.
3. Variables را براساس `.env.example` تنظیم کنید.
4. در حالت Polling فقط یک Replica اجرا کنید؛ برای چند Replica از Webhook استفاده کنید.
5. Start Command دستی نگذارید؛ `railway.toml` و Dockerfile مسیر اجرا را تعیین می‌کنند.
6. Health عمومی: `/healthz` — Readiness سخت‌گیرانه: `/readyz`.
7. بعد از Deploy، Smoke Test تلگرام و `scripts/live_staging_attestation.py` را در محیط آزمایشی اجرا کنید.

## مسیر دادهٔ مشترک

- **سیگنال:** Mini App/ربات → `scheduled_signals` → Worker مشترک → کانال‌ها → رکورد Canonical → Feed مینی‌اپ.
- **تیکت:** Mini App/ربات → `tickets` → تاریخچهٔ مشترک → `automation_outbox` → اعلان تلگرام.
- **VIP:** رسید Mini App/ربات → سفارش مشترک → تأیید ادمین → Entitlement مشترک.
- **ژورنال:** معاملهٔ دستی یا سیگنال گرفته‌شده → Repository مشترک → آمار و PDF.

## فایل‌های عملیاتی مهم

- `RELEASE_NOTES_V8.15.1_FA.md`
- `PRODUCTION_DEPLOYMENT_CHECKLIST_FA.md`
- `RAILWAY_ENVIRONMENT_CHECKLIST_FA.md`
- `TELEGRAM_SMOKE_CHECKLIST_FA.md`
- `POSTGRESQL_CHECKLIST_FA.md`
- `REDIS_CHECKLIST_FA.md`
- `DISASTER_RECOVERY_RUNBOOK_FA.md`

### سازگاری با کنترل کیفیت نسخه‌های قدیمی

خط مبنای تاریخی نسخه 8.3 با گزینه `--known-handlers 446` ثبت شده بود. در نسخه 8.12 شمارش Handler باید از Build Check و Manifest جاری خوانده شود و عدد قدیمی صرفاً برای عبور تست سازگاری نگه داشته شده است.

## Release parity fixes in 8.15.1
- Railway and container readiness checks use `/readyz`; `/healthz` is liveness only.
- Mini App reads never run legacy signal backfills. Legacy projection belongs to migration/event workers.
- Signal pagination consumes canonical keyset pages before filtering/deduplication, preventing cursor skips.
- Ticket attachments and custom signal templates support Railway persistent-volume roots.
- Orphaned, unclaimed ticket uploads have a dedicated cleanup job.
- Quality inputs (`tests`, `pytest.ini`, dev requirements, and `Dockerfile.quality`) ship in the final archive.
- The included quality proof describes only checks executed against this exact source fingerprint. Live Telegram/PostgreSQL/Redis/Docker attestation remains explicitly deferred until those services are supplied.

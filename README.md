# HH Goa 2026 — Final Builder ID Generator v6

## X sharing fix

The Share to X button now uses the official X Tweet Web Intent:

`https://x.com/intent/tweet`

instead of the unsupported `/intent/post` route. X's current documentation lists `/intent/tweet` as the Tweet Web Intent and says Web Intents are mobile-web friendly and can use native iOS/Android app handlers when installed.

The generated result still has a public share page with Open Graph/X image metadata, so the generated graphic can appear as the link preview in the post. A web intent does not directly upload/attach a local PNG; doing that would require an authenticated X media upload flow. The link-preview approach preserves the task's no-signup/no-login requirement for the generator itself.

## Run

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Render

Build:
`pip install -r requirements.txt`

Start:
`gunicorn app:app --workers 2 --threads 4 --timeout 60`

Set `PUBLIC_BASE_URL` to the public HTTPS Render URL.

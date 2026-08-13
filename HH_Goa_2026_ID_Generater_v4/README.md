# HH Goa 2026 — Final Builder ID Generator v4

Mobile-first final version.

## Flow

1. Upload a photo.
2. Enter name, stack/role and builder mode.
3. Builder title is auto-generated.
4. Generate one geometric HH Goa 2026 Builder ID.
5. Download the PNG.
6. Share to X with #FrameInGoa.

## Mobile UX

- Responsive layout from 320px phones to desktop.
- Large touch-friendly upload zone.
- 16px form controls to prevent iOS Safari zoom.
- Single-column detail form on phones.
- Sticky Generate button near the bottom of the screen.
- Safe-area padding for iPhone home indicators.
- Large full-width Download and Share buttons.
- Generated image scales to the phone width.
- No separate native app is required.

## Local run

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

To test from a phone on the same Wi-Fi, run the server on `0.0.0.0` (already configured), find the PC's IPv4 address with `ipconfig`, then open:

`http://YOUR-PC-IP:5000`

## Production

Deploy the Flask app to Render with:

Build:
`pip install -r requirements.txt`

Start:
`gunicorn app:app --workers 2 --threads 4 --timeout 60`

Set `PUBLIC_BASE_URL` to the public HTTPS URL so X can resolve the share page and its OG image.

## Note

The visual frame is an original geometric implementation inspired by the supplied reference. Use official HH Goa logo/brand assets only if you have permission to use them.

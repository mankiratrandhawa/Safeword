# SafeWord — Zero-Trust Family Verification Against AI Voice Scams (v0.1)

**SafeWord** is a Python + HTML security prototype designed to stop AI voice-cloning scams. Instead of relying on static family passwords that get forgotten or reused, SafeWord uses **HMAC-SHA256 time-based cryptography (TOTP)** to generate a rotating 2-word verification phrase every 60 seconds across synced family devices.

## Key Features
- **Rotating 2-Word SafeWord (HMAC-SHA256):** Deterministically rotates every 60 seconds using a shared Family Vault Key, with a 60-second grace window for calls crossing the minute mark.
- **Duress Phrase (Silent Alarm):** Generates a secondary rotating phrase that appears normal to an attacker while silently logging a high-priority `DURESS ALERT` on the backend.
- **Instant Caller Verification:** Real-time verification endpoint (`/api/verify`) that flags mismatched phrases as potential AI voice-clone attempts.
- **Live Security Audit Log:** Tracks system events, verified callers, duress alerts, and manual scam reports from the Python Flask backend.

## Tech Stack
- **Backend:** Python, Flask, `hmac`, `hashlib`
- **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript (Fetch API)

## Run Locally
```bash
git clone [https://github.com/YOUR-USERNAME/safeword.git](https://github.com/YOUR-USERNAME/safeword.git)
cd safeword
pip install -r requirements.txt
python app.py
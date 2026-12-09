import hmac
import hashlib
import time
from datetime import datetime
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Default shared family secret (can be changed live in the UI)
FAMILY_SECRET = "SAFEWORD-FAMILY-VAULT-2026"
INTERVAL = 60  # Phrase rotates every 60 seconds

ADJECTIVES = [
    "AMBER", "SILVER", "COBALT", "CRIMSON", "EMERALD", "GOLDEN",
    "FROST", "IRON", "SOLAR", "LUNAR", "VELVET", "GRANITE",
    "CEDAR", "CORAL", "INDIGO", "SCARLET", "SUMMIT", "HARBOR"
]

NOUNS = [
    "FALCON", "BRIDGE", "COMPASS", "LANTERN", "ANCHOR", "CANYON",
    "BEACON", "TIMBER", "GLACIER", "ORCHARD", "FALCON", "VOYAGER",
    "CITADEL", "HORIZON", "MEADOW", "QUARRY", "PHOENIX", "REDWOOD"
]

audit_logs = [
    {
        "time": datetime.now().strftime("%H:%M:%S"),
        "status": "SYSTEM",
        "detail": "SafeWord Zero-Trust Engine initialized (60s TOTP rotation active)."
    }
]


def derive_phrase(secret: str, step: int, salt: str = "SAFE") -> str:
    """Generate a deterministic 2-word phrase using HMAC-SHA256."""
    msg = f"{salt}:{step}".encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).digest()
    adj = ADJECTIVES[digest[0] % len(ADJECTIVES)]
    noun = NOUNS[digest[1] % len(NOUNS)]
    return f"{adj} {noun}"


def log_event(status: str, detail: str):
    audit_logs.insert(0, {
        "time": datetime.now().strftime("%H:%M:%S"),
        "status": status,
        "detail": detail
    })
    del audit_logs[25:]  # Keep the 25 most recent events


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/current")
def get_current():
    now = int(time.time())
    step = now // INTERVAL
    remaining = INTERVAL - (now % INTERVAL)

    return jsonify({
        "safeword": derive_phrase(FAMILY_SECRET, step, "SAFE"),
        "duress": derive_phrase(FAMILY_SECRET, step, "DURESS"),
        "remaining": remaining,
        "interval": INTERVAL,
        "vault_key": FAMILY_SECRET
    })


@app.route("/api/verify", methods=["POST"])
def verify_caller():
    data = request.get_json(force=True)
    spoken = " ".join(data.get("phrase", "").strip().upper().split())
    caller = data.get("caller", "Unknown Caller").strip() or "Unknown Caller"

    now = int(time.time())
    step = now // INTERVAL

    # Check current 60s window + previous 60s window (grace period for calls crossing the minute mark)
    valid_safewords = {
        derive_phrase(FAMILY_SECRET, step, "SAFE"),
        derive_phrase(FAMILY_SECRET, step - 1, "SAFE")
    }
    valid_duress = {
        derive_phrase(FAMILY_SECRET, step, "DURESS"),
        derive_phrase(FAMILY_SECRET, step - 1, "DURESS")
    }

    if spoken in valid_safewords:
        log_event("VERIFIED", f"Caller '{caller}' matched rotating SafeWord.")
        return jsonify({"result": "verified", "message": f"VERIFIED FAMILY: '{caller}' passed Zero-Trust check."})

    if spoken in valid_duress:
        log_event("DURESS ALERT", f"SILENT ALARM triggered by '{caller}' using Duress Phrase!")
        return jsonify({"result": "duress", "message": f"DURESS PHRASE DETECTED: Silent emergency alert logged for '{caller}'."})

    log_event("SCAM WARNING", f"FAILED check for '{caller}' (input: '{spoken or 'EMPTY'}'). Possible AI voice clone.")
    return jsonify({"result": "failed", "message": f"VERIFICATION FAILED: Hang up immediately. Possible AI voice-clone scam."})


@app.route("/api/scam-alert", methods=["POST"])
def report_scam():
    data = request.get_json(force=True)
    note = data.get("note", "Suspicious AI voice call reported manually.").strip()
    log_event("SCAM REPORTED", note)
    return jsonify({"ok": True})


@app.route("/api/vault", methods=["POST"])
def update_vault():
    global FAMILY_SECRET
    data = request.get_json(force=True)
    new_key = data.get("vault_key", "").strip()
    if len(new_key) < 4:
        return jsonify({"error": "Vault key must be at least 4 characters."}), 400
    FAMILY_SECRET = new_key
    log_event("SYSTEM", "Family Vault Secret Key rotated. All synced devices updated.")
    return jsonify({"ok": True})


@app.route("/api/logs")
def get_logs():
    return jsonify({"logs": audit_logs})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import Flask, render_template, request, url_for
import qrcode


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
QR_FOLDER = BASE_DIR / "static" / "qr_codes"
QR_FOLDER.mkdir(parents=True, exist_ok=True)


def build_payload(form_data):
    payload_type = form_data.get("payload_type", "text")

    if payload_type == "url":
        return form_data.get("url", "").strip()

    if payload_type == "contact":
        full_name = form_data.get("full_name", "").strip()
        email = form_data.get("email", "").strip()
        phone = form_data.get("phone", "").strip()
        organization = form_data.get("organization", "").strip()
        title = form_data.get("title", "").strip()
        if not any([full_name, email, phone, organization, title]):
            return ""
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"FN:{full_name}",
        ]
        if organization:
            lines.append(f"ORG:{organization}")
        if title:
            lines.append(f"TITLE:{title}")
        if phone:
            lines.append(f"TEL:{phone}")
        if email:
            lines.append(f"EMAIL:{email}")
        lines.append("END:VCARD")
        return "\n".join(lines)

    return form_data.get("text", "").strip()


def save_qr_code(payload):
    image = qrcode.make(payload)
    filename = f"qr_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{uuid4().hex[:8]}.png"
    file_path = QR_FOLDER / filename
    image.save(file_path)
    return filename


@app.route("/", methods=["GET", "POST"])
def home():
    qr_url = None
    error = None
    form_values = {
        "payload_type": "text",
        "text": "",
        "url": "",
        "full_name": "",
        "email": "",
        "phone": "",
        "organization": "",
        "title": "",
    }

    if request.method == "POST":
        form_values.update(request.form.to_dict())
        payload = build_payload(request.form)

        if not payload:
            error = "Enter text, a URL, or contact details before generating a QR code."
        else:
            filename = save_qr_code(payload)
            qr_url = url_for("static", filename=f"qr_codes/{filename}")

    return render_template("index.html", qr_url=qr_url, error=error, form_values=form_values)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
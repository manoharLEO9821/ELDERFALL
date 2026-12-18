"""
website.py - Flask dashboard displaying logged fall events and snapshots from events.csv.
"""
import csv
import os
from flask import Flask, render_template_string, send_from_directory
import config

app = Flask(__name__)
os.makedirs(config.SNAPSHOT_DIR, exist_ok=True)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta http-equiv="refresh" content="10" />
  <title>ElderFall Monitoring Dashboard</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #f4f7fb; color: #1e293b; margin: 0; padding: 24px; }
    .container { max-width: 980px; margin: 0 auto; }
    header { background: #ffffff; padding: 20px 24px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); margin-bottom: 24px; display: flex; justify-content: space-between; align-items: center; }
    h1 { margin: 0; color: #0f4c81; font-size: 1.5rem; }
    .meta { font-size: 0.9rem; color: #475569; margin-top: 4px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; }
    .card { background: #ffffff; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
    .card img { width: 100%; height: 200px; object-fit: cover; display: block; background: #e2e8f0; }
    .card-body { padding: 14px 16px; }
    .badge-alert { display: inline-block; background: #fee2e2; color: #b91c1c; font-weight: 600; font-size: 0.78rem; padding: 3px 8px; border-radius: 4px; margin-bottom: 8px; }
    .badge-cancel { display: inline-block; background: #fef3c7; color: #b45309; font-weight: 600; font-size: 0.78rem; padding: 3px 8px; border-radius: 4px; margin-bottom: 8px; }
    .time { font-size: 0.88rem; color: #475569; font-weight: 500; }
    .empty { background: #ffffff; padding: 36px; text-align: center; border-radius: 10px; color: #64748b; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>ElderFall Monitoring Dashboard</h1>
        <div class="meta">Primary Caregiver: <strong>{{ primary }}</strong> | Backup: <strong>{{ backup }}</strong></div>
      </div>
      <div class="meta">Total Logs: <strong>{{ events|length }}</strong></div>
    </header>

    {% if events %}
      <div class="grid">
        {% for row in events %}
          <div class="card">
            {% if row.snapshot_file %}
              <img src="/snapshots/{{ row.snapshot_file }}" alt="Fall snapshot" />
            {% endif %}
            <div class="card-body">
              {% if row.event == 'FALL_ALERT_SENT' %}
                <span class="badge-alert">FALL ALERT SENT</span>
              {% else %}
                <span class="badge-cancel">{{ row.event }}</span>
              {% endif %}
              <div class="time">{{ row.timestamp }}</div>
            </div>
          </div>
        {% endfor %}
      </div>
    {% else %}
      <div class="empty">No fall events recorded in {{ log_file }} yet.</div>
    {% endif %}
  </div>
</body>
</html>
"""


def _read_events():
    if not os.path.exists(config.LOG_FILE):
        return []
    rows = []
    with open(config.LOG_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            snap = row.get("snapshot", "").strip()
            row["snapshot_file"] = os.path.basename(snap) if snap else ""
            rows.append(row)
    rows.reverse()  # Show latest events first
    return rows


@app.route("/")
def index():
    events = _read_events()
    numbers = getattr(config, "CAREGIVER_PHONE_NUMBERS", [config.CAREGIVER_PHONE_NUMBER])
    primary = numbers[0] if len(numbers) > 0 else "Not set"
    backup = numbers[1] if len(numbers) > 1 else "None"
    return render_template_string(
        HTML_TEMPLATE,
        events=events,
        log_file=config.LOG_FILE,
        primary=primary,
        backup=backup,
    )


@app.route("/snapshots/<path:filename>")
def snapshots(filename):
    return send_from_directory(config.SNAPSHOT_DIR, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
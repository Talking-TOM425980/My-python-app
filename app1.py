
import os
import sqlite3
import time
from flask import Flask, render_template_string, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = os.urandom(24)

DB_PATH = "/tmp/database.db" if os.path.exists("/tmp") else "database.db"

# --- Embedded Biodiversity Presentation Theme Templates ---

SETUP_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Fairview Biodiversity - System Configuration</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #1b3b2b;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            color: #1b3b2b;
        }
        .card {
            background: linear-gradient(145deg, #ffffff 0%, #f4f0e6 65%, #e9eee6 100%);
            padding: 45px 35px;
            border-radius: 20px;
            border: 1px solid rgba(255,255,255,0.8);
            width: 400px;
            text-align: center;
            box-shadow: 0 12px 35px rgba(0,0,0,0.28),
                        inset 0 2px 5px rgba(255,255,255,0.95);
        }
        h2 {
            margin: 0 0 10px 0;
            font-size: 26px;
            text-transform: uppercase;
            color: #1b3b2b;
            letter-spacing: 1px;
        }
        p.subtitle {
            color: #405d52;
            font-size: 14px;
            margin-bottom: 25px;
        }
        input {
            width: 100%;
            padding: 14px;
            margin: 10px 0;
            background: #ffffff;
            border: 1px solid #2d6a4f;
            border-radius: 10px;
            color: #1b3b2b;
            font-size: 15px;
            outline: none;
            text-align: center;
        }
        button {
            width: 100%;
            padding: 14px;
            margin-top: 20px;
            background: linear-gradient(145deg, #3c8060, #2d6a4f);
            color: #f4f0e6;
            border: 1px solid rgba(255,255,255,0.35);
            border-radius: 10px;
            font-weight: 700;
            text-transform: uppercase;
            font-size: 14px;
            letter-spacing: 1px;
            cursor: pointer;
            transition: background 0.3s, transform 0.2s;
            box-shadow: 0 4px 12px rgba(27,59,43,0.2),
                        inset 0 1px 2px rgba(255,255,255,0.35);
        }
        button:hover {
            background: #1b3b2b;
            transform: translateY(-1px);
        }
        .error-msg {
            background: rgba(217, 4, 41, 0.1);
            color: #d90429;
            padding: 10px;
            border-radius: 8px;
            margin-bottom: 15px;
            font-size: 13px;
            font-weight: 600;
        }
    </style>
</head>
<body>
    <div class="card">
        <h2>Fairview Biodiversity</h2>
        <p class="subtitle">Enter a designation for your automated prototype system.</p>
        {% if error %}<div class="error-msg">{{ error }}</div>{% endif %}
        <form method="POST" action="/setup-system">
            <input type="text" name="system_name" placeholder="e.g., Sprout" required autocomplete="off"><br>
            <button type="submit">Initialize Prototype</button>
        </form>
    </div>
</body>
</html>
"""

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Fairview Biodiversity - Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #1b3b2b;
            color: #1b3b2b;
            min-height: 100vh;
            margin: 0;
            padding: 25px;
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: linear-gradient(145deg, #ffffff 0%, #f4f0e6 65%, #e9eee6 100%);
            padding: 20px 30px;
            border-radius: 16px;
            border: 1px solid rgba(255,255,255,0.8);
            max-width: 950px;
            margin: 0 auto 25px auto;
            box-shadow: 0 8px 25px rgba(0,0,0,0.22),
                        inset 0 2px 5px rgba(255,255,255,0.95);
        }
        .header h2 {
            margin: 0;
            font-size: 18px;
            font-weight: 700;
            color: #1b3b2b;
        }
        .header h2 span { color: #2d6a4f; }

        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            max-width: 950px;
            margin: 0 auto;
        }

        .action-card {
            background: linear-gradient(145deg, #ffffff 0%, #f4f0e6 65%, #e9eee6 100%);
            border: 1px solid rgba(255,255,255,0.8);
            border-radius: 16px;
            padding: 25px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 8px 25px rgba(0,0,0,0.22),
                        inset 0 2px 5px rgba(255,255,255,0.95);
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .action-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 30px rgba(0,0,0,0.27),
                        inset 0 2px 5px rgba(255,255,255,0.95);
        }
        .action-title {
            font-size: 18px;
            font-weight: 700;
            color: #2d6a4f;
            margin-bottom: 8px;
        }
        .action-desc {
            font-size: 13px;
            color: #405d52;
            line-height: 1.5;
            margin-bottom: 20px;
            flex-grow: 1;
        }

        .btn-action {
            width: 100%;
            padding: 14px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.3);
            font-size: 14px;
            font-weight: 700;
            text-transform: uppercase;
            cursor: pointer;
            transition: background 0.3s;
            letter-spacing: 0.5px;
            box-shadow: 0 4px 12px rgba(27,59,43,0.18),
                        inset 0 1px 2px rgba(255,255,255,0.3);
        }
        .btn-motor {
            background: linear-gradient(145deg, #3c8060, #2d6a4f);
            color: #f4f0e6;
        }
        .btn-motor:hover { background: #1b3b2b; }
        .btn-power { background: #d90429; color: #ffffff; }
        .btn-power:hover { background: #b50322; }
        .btn-live { background: #405d52; color: #f4f0e6; }
        .btn-live:hover { background: #2d6a4f; }

        .full-card {
            grid-column: 1 / -1;
            background: linear-gradient(145deg, #ffffff 0%, #f4f0e6 65%, #e9eee6 100%);
            border: 1px solid rgba(255,255,255,0.8);
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.22),
                        inset 0 2px 5px rgba(255,255,255,0.95);
        }
        .telemetry-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        .telemetric-box {
            background: linear-gradient(145deg, #ffffff, #f1f5ef);
            border: 1px solid #d5dfd6;
            border-radius: 12px;
            padding: 15px 20px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            box-shadow: 0 5px 14px rgba(27,59,43,0.10),
                        inset 0 2px 4px rgba(255,255,255,0.95);
        }
        .telemetric-label {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #405d52;
            font-weight: 700;
        }
        .telemetric-value {
            font-size: 20px;
            font-weight: 700;
            color: #1b3b2b;
        }
        .soil-rating {
            display: inline-block;
            width: fit-content;
            padding: 5px 11px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.6px;
            background: rgba(45,106,79,0.12);
            color: #2d6a4f;
            border: 1px solid rgba(45,106,79,0.35);
        }
        .soil-rating.needs-water {
            background: rgba(217,4,41,0.10);
            color: #b50322;
            border-color: rgba(217,4,41,0.35);
        }

        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-weight: 700;
            text-transform: uppercase;
            font-size: 12px;
        }
        .on {
            background-color: rgba(45, 106, 79, 0.15);
            color: #2d6a4f;
            border: 1px solid #2d6a4f;
        }
        .off {
            background-color: rgba(217, 4, 41, 0.15);
            color: #d90429;
            border: 1px solid #d90429;
        }

        .lcd-container {
            margin-top: 15px;
            background: #1b3b2b;
            color: #52b788;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #2d6a4f;
            font-family: 'Courier New', Courier, monospace;
            font-size: 14px;
            white-space: pre-wrap;
        }

        .custom-group {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        .custom-input-box {
            display: flex;
            flex-direction: column;
            gap: 5px;
        }
        .custom-input-box label {
            font-size: 12px;
            color: #405d52;
            text-transform: uppercase;
            font-weight: 700;
        }
        select, input[type="text"] {
            background: #ffffff;
            border: 1px solid #2d6a4f;
            border-radius: 8px;
            padding: 10px;
            color: #1b3b2b;
            outline: none;
            font-size: 14px;
        }

        .reconfigure-btn {
            color: #f4f0e6;
            background: linear-gradient(145deg, #527565, #405d52);
            text-decoration: none;
            font-weight: 600;
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 13px;
            transition: background 0.2s;
            box-shadow: 0 3px 9px rgba(27,59,43,0.18),
                        inset 0 1px 2px rgba(255,255,255,0.25);
        }
        .reconfigure-btn:hover { background: #2d6a4f; }
    </style>
    <script>
        let systemName = "{{ system_name }}";
        let refreshInterval = 2000;
        let timerId = null;
        let soilNeedsWaterNotified = false;

        async function fetchStatus() {
            try {
                let response = await fetch('/api/status');
                let data = await response.json();

                let stateElem = document.getElementById('state');

                stateElem.innerText = data.state;
                stateElem.className = 'status-badge ' + (data.state.toLowerCase() === 'on' ? 'on' : 'off');

                let soilValue = Number(data.soil_moisture);
                let soilRating = document.getElementById('soil-rating');

                if (data.soil_data_available && Number.isFinite(soilValue)) {
                    document.getElementById('soil-val').innerText = soilValue.toFixed(4);

                    if (soilValue >= 0.40) {
                        soilRating.innerText = "GOOD";
                        soilRating.className = "soil-rating";
                        soilNeedsWaterNotified = false;
                    } else {
                        soilRating.innerText = "NEEDS WATER";
                        soilRating.className = "soil-rating needs-water";
                        if (!soilNeedsWaterNotified) {
                            alert("Your soil needs water. Consider starting the watering motor.");
                            soilNeedsWaterNotified = true;
                        }
                    }
                } else {
                    document.getElementById('soil-val').innerText = "--";
                    soilRating.innerText = "WAITING FOR DATA";
                    soilRating.className = "soil-rating";
                    soilNeedsWaterNotified = false;
                }

                document.getElementById('temp-val').innerText =
                    (data.temperature !== undefined ? data.temperature.toFixed(1) + " °C" : "-- °C");

                document.getElementById('humid-val').innerText =
                    (data.humidity !== undefined ? data.humidity.toFixed(1) + "% RH" : "-- % RH");

                document.getElementById('header-title').innerHTML =
                    `Prototype System: <span id="disp-sys-name">${systemName}</span>`;

                document.getElementById('lcd').innerText = data.lcd_text;
            } catch (err) {
                console.error("Error fetching status:", err);
            }
        }

        async function triggerWaterMotor() {
            let duration = prompt("How many seconds would you like to hydrate your soil?", "5");

            if (duration === null || duration.trim() === "") {
                return;
            }

            let seconds = Number(duration);

            if (!Number.isInteger(seconds) || seconds <= 0 || seconds > 3600) {
                alert("Please enter a whole number between 1 and 3600 seconds.");
                return;
            }

            if (!confirm(`Are you sure you want to run the water motor for ${seconds} seconds?`)) {
                return;
            }

            try {
                let response = await fetch('/api/device', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        action: 'ON',
                        duration: seconds,
                        lcd_text: `[WEB]: Motor running for ${seconds}s...`
                    })
                });

                let data = await response.json();

                if (!response.ok) {
                    throw new Error(data.error || "The server could not start the motor.");
                }

                fetchStatus();
                alert(`Motor command sent. The pump will run for ${seconds} seconds.`);
            } catch (err) {
                console.error("Motor command error:", err);
                alert("Could not send the motor command: " + err.message);
            }
        }

        async function toggleSystemPower() {
            let stateElem = document.getElementById('state');
            let newState = (stateElem.innerText.toLowerCase() === 'on') ? 'OFF' : 'ON';
            let confirmationMessage = newState === 'ON'
                ? "Are you sure you want to turn the system ON?"
                : "Are you sure you want to turn the system OFF?";

            if (!confirm(confirmationMessage)) {
                return;
            }

            await fetch('/api/device', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action: newState, lcd_text: `[POWER]: Toggled to ${newState}` })
            });
            fetchStatus();
        }

        function toggleLiveTelemetry() {
            let telemetrySection = document.getElementById('telemetry-section');
            telemetrySection.style.display = telemetrySection.style.display === 'none' ? 'block' : 'none';
        }

        function updateRobotName() {
            let inputName = document.getElementById('robot_name_input').value.trim();
            if (inputName) {
                systemName = inputName;
                document.getElementById('disp-sys-name').innerText = systemName;
                alert(`System name updated to: ${systemName}`);
            }
        }

        function updatePollRate(val) {
            refreshInterval = parseInt(val);
            if (timerId) clearInterval(timerId);
            timerId = setInterval(fetchStatus, refreshInterval);
        }

        window.onload = function() {
            fetchStatus();
            timerId = setInterval(fetchStatus, refreshInterval);
        };
    </script>
</head>
<body>
    <div class="header">
        <h2 id="header-title">Prototype System: <span id="disp-sys-name">{{ system_name }}</span></h2>
        <div><a href="/setup-system" class="reconfigure-btn">Configure Name</a></div>
    </div>

    <div class="dashboard-grid">
        <div class="action-card">
            <div>
                <div class="action-title">Hydrate Soil (Motor)</div>
                <div class="action-desc">Engages water motor with custom duration and 0.4 moisture target limits.</div>
            </div>
            <button onclick="triggerWaterMotor()" class="btn-action btn-motor">Start Motor</button>
        </div>

        <div class="action-card">
            <div>
                <div class="action-title">System On/Off</div>
                <div class="action-desc">Master power control for your remote water setup.</div>
            </div>
            <button onclick="toggleSystemPower()" class="btn-action btn-power">Toggle Power</button>
        </div>

        <div class="action-card">
            <div>
                <div class="action-title">Live Feed Screen</div>
                <div class="action-desc">Toggle telemetry feed view showing real-time sensor and LCD feedback.</div>
            </div>
            <button onclick="toggleLiveTelemetry()" class="btn-action btn-live">Toggle Status Feed</button>
        </div>

        <div id="telemetry-section" class="full-card">
            <h3 style="color:#2d6a4f; margin-top:0; margin-bottom: 5px;">Live Telemetry & Diagnostics</h3>
            <p style="color: #405d52; font-size: 13px; margin-top: 0;">Real-time independent status cards updating directly from your hardware.</p>

            <div class="telemetry-grid">
                <div class="telemetric-box">
                    <span class="telemetric-label">System State</span>
                    <div><span id="state" class="status-badge off">Loading...</span></div>
                </div>
                <div class="telemetric-box">
                    <span class="telemetric-label">Soil Moisture</span>
                    <span id="soil-val" class="telemetric-value">0.0000</span>
                    <span id="soil-rating" class="soil-rating">NEEDS WATER</span>
                </div>
                <div class="telemetric-box">
                    <span class="telemetric-label">Temperature</span>
                    <span id="temp-val" class="telemetric-value">-- °C</span>
                </div>
                <div class="telemetric-box">
                    <span class="telemetric-label">Air Humidity</span>
                    <span id="humid-val" class="telemetric-value">-- % RH</span>
                </div>
            </div>

            <h4 style="color:#2d6a4f; margin-top: 25px; margin-bottom: 10px;">Hardware LCD Feed Output:</h4>
            <div id="lcd" class="lcd-container">Connecting to hardware feed...</div>
        </div>

        <div class="full-card">
            <h3 style="color:#2d6a4f; margin-top:0;">System Customization</h3>
            <div class="custom-group">
                <div class="custom-input-box">
                    <label>Rename Prototype</label>
                    <input type="text" id="robot_name_input" placeholder="{{ system_name }}">
                    <button onclick="updateRobotName()" style="margin-top:5px; padding:8px; background:#2d6a4f; color:#f4f0e6; border:none; border-radius:6px; font-weight:700; cursor:pointer;">Update</button>
                </div>
                <div class="custom-input-box">
                    <label>Refresh Rate</label>
                    <select onchange="updatePollRate(this.value)">
                        <option value="1000">Fast (Every 1s)</option>
                        <option value="2000" selected>Normal (Every 2s)</option>
                        <option value="5000">Eco (Every 5s)</option>
                    </select>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""


# --- Database Connection & Setup ---

def get_db_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                water_system_name TEXT NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                device_state TEXT NOT NULL,
                soil_moisture REAL DEFAULT 0.0,
                soil_updated_at REAL DEFAULT 0,
                temperature REAL DEFAULT 0.0,
                humidity REAL DEFAULT 0.0,
                lcd_text TEXT NOT NULL,
                pump_until REAL DEFAULT 0
            )
        ''')

        # Add humidity and pump timer to databases created by older versions.
        cursor.execute("PRAGMA table_info(telemetry)")
        telemetry_columns = [column[1] for column in cursor.fetchall()]

        if "humidity" not in telemetry_columns:
            cursor.execute("ALTER TABLE telemetry ADD COLUMN humidity REAL DEFAULT 0.0")

        if "pump_until" not in telemetry_columns:
            cursor.execute("ALTER TABLE telemetry ADD COLUMN pump_until REAL DEFAULT 0")

        if "soil_updated_at" not in telemetry_columns:
            cursor.execute("ALTER TABLE telemetry ADD COLUMN soil_updated_at REAL DEFAULT 0")

        cursor.execute('''
            INSERT OR IGNORE INTO system_config (id, water_system_name)
            VALUES (1, 'Sprout')
        ''')

        # Update the previous built-in default without overwriting a custom name.
        cursor.execute('''
            UPDATE system_config
            SET water_system_name = 'Sprout'
            WHERE id = 1 AND water_system_name = 'Biodiversity Prototype Alpha'
        ''')

        cursor.execute('''
            INSERT OR IGNORE INTO telemetry (id, device_state, soil_moisture, temperature, lcd_text, pump_until)
            VALUES (1, 'off', 0.0, 0.0, 'System Initializing...\\nWaiting for Raspberry Pi connection...', 0)
        ''')

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database Initialization Error: {e}")


init_db()


# --- Routes (No Login / Register Required) ---

@app.route("/")
def home():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT water_system_name FROM system_config WHERE id = 1")
        config = cursor.fetchone()
        conn.close()

        if not config or not config["water_system_name"]:
            return redirect(url_for("setup_system"))

        return redirect(url_for("dashboard"))
    except Exception:
        return redirect(url_for("setup_system"))


@app.route("/setup-system", methods=["GET", "POST"])
def setup_system():
    if request.method == "POST":
        system_name = request.form.get("system_name")
        if not system_name:
            return render_template_string(SETUP_HTML, error="Water system name is required")

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE system_config SET water_system_name = ? WHERE id = 1", (system_name,))
            conn.commit()
            conn.close()
            return redirect(url_for("dashboard"))
        except Exception as e:
            return render_template_string(SETUP_HTML, error=f"Database Error: {e}")

    return render_template_string(SETUP_HTML, error=None)


@app.route("/dashboard")
def dashboard():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT water_system_name FROM system_config WHERE id = 1")
        config = cursor.fetchone()
        conn.close()

        if not config or not config["water_system_name"]:
            return redirect(url_for("setup_system"))

        return render_template_string(DASHBOARD_HTML, system_name=config["water_system_name"])
    except Exception:
        return redirect(url_for("setup_system"))


# --- Real-Time API Routes ---

@app.route("/api/status", methods=["GET"])
def get_status():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT device_state, soil_moisture, soil_updated_at, temperature, humidity, lcd_text, pump_until FROM telemetry WHERE id = 1")
        row = cursor.fetchone()
        conn.close()

        if row:
            pump_on = (
                str(row["device_state"]).strip().lower() in ("on", "true", "1")
                and (row["pump_until"] or 0) > time.time()
            ) if (row["pump_until"] or 0) > 0 else (
                str(row["device_state"]).strip().lower() in ("on", "true", "1")
            )

            return jsonify(
                state="on" if pump_on else "off",
                pump=pump_on,
                soil_moisture=row["soil_moisture"],
                soil_data_available=(
                    row["soil_updated_at"] is not None
                    and row["soil_updated_at"] > 0
                    and time.time() - row["soil_updated_at"] <= 10
                ),
                temperature=row["temperature"],
                humidity=row["humidity"],
                lcd_text=row["lcd_text"]
            )
        return jsonify(state="off", pump=False, soil_moisture=0.0, soil_data_available=False, temperature=0.0, humidity=0.0, lcd_text="System Initializing...")
    except Exception as e:
        return jsonify(state="off", pump=False, soil_moisture=0.0, soil_data_available=False, temperature=0.0, humidity=0.0, lcd_text=f"Database error: {e}"), 500


@app.route("/api/device", methods=["POST"])
def control_device():
    data = request.get_json(silent=True) or {}
    new_state = data.get("action")
    new_duration = data.get("duration")

    # Accept both the old website field (soil) and the hardware field (soil_moisture).
    new_soil = data.get("soil_moisture", data.get("soil"))
    new_temp = data.get("temperature")
    new_humidity = data.get("humidity")
    new_lcd = data.get("lcd_text")

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Update only fields included in this request. This lets hardware telemetry
        # arrive without overwriting the pump state controlled by the website.
        updates = []
        values = []

        if new_state is not None:
            state_text = str(new_state).strip().lower()

            if state_text in ("on", "true", "1"):
                updates.append("device_state = ?")
                values.append("on")

                if new_duration is not None:
                    duration = int(new_duration)

                    if duration <= 0 or duration > 3600:
                        conn.close()
                        return jsonify(error="Duration must be between 1 and 3600 seconds."), 400

                    updates.append("pump_until = ?")
                    values.append(time.time() + duration)
                else:
                    # Manual power ON remains on until manually switched OFF.
                    updates.append("pump_until = ?")
                    values.append(0)

            elif state_text in ("off", "false", "0"):
                updates.append("device_state = ?")
                values.append("off")
                updates.append("pump_until = ?")
                values.append(0)

            else:
                conn.close()
                return jsonify(error="Invalid pump action."), 400

        if new_soil is not None:
            updates.append("soil_moisture = ?")
            values.append(float(new_soil))
            updates.append("soil_updated_at = ?")
            values.append(time.time())
        if new_temp is not None:
            updates.append("temperature = ?")
            values.append(float(new_temp))
        if new_humidity is not None:
            updates.append("humidity = ?")
            values.append(float(new_humidity))
        if new_lcd is not None:
            updates.append("lcd_text = ?")
            values.append(str(new_lcd))
        elif any(value is not None for value in (new_soil, new_temp, new_humidity)):
            # The hardware does not send lcd_text, so create a useful live feed
            # from the sensor readings instead of leaving the page at initialization.
            current = []
            if new_temp is not None:
                current.append(f"Temperature: {float(new_temp):.2f} C")
            if new_humidity is not None:
                current.append(f"Air Humid: {float(new_humidity):.2f}%")
            if new_soil is not None:
                current.append(f"Soil Moisture: {float(new_soil):.4f}")
            updates.append("lcd_text = ?")
            values.append("\\n".join(current))

        if updates:
            cursor.execute(
                "UPDATE telemetry SET " + ", ".join(updates) + " WHERE id = 1",
                values
            )

        conn.commit()

        cursor.execute("SELECT device_state, soil_moisture, soil_updated_at, temperature, humidity, lcd_text, pump_until FROM telemetry WHERE id = 1")
        row = cursor.fetchone()
        conn.close()

        if row:
            stored_state = str(row["device_state"]).strip().lower() in ("on", "true", "1")
            pump_until = row["pump_until"] or 0
            pump_on = stored_state and (pump_until == 0 or time.time() < pump_until)

            return jsonify(
                state="on" if pump_on else "off",
                pump=pump_on,
                soil_moisture=row["soil_moisture"],
                soil_data_available=(
                    row["soil_updated_at"] is not None
                    and row["soil_updated_at"] > 0
                    and time.time() - row["soil_updated_at"] <= 10
                ),
                temperature=row["temperature"],
                humidity=row["humidity"],
                lcd_text=row["lcd_text"],
                refresh_rate=2
            )
        return jsonify(state="off", pump=False, soil_moisture=0.0, soil_data_available=False, temperature=0.0, humidity=0.0, lcd_text="", refresh_rate=2)
    except Exception as e:
        return jsonify(error=str(e)), 500


# --- Server Start ---

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

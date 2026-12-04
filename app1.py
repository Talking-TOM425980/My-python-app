
import os
import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "sprout-development-key")

DB_PATH = "/tmp/database.db" if os.path.exists("/tmp") else "database.db"


# ---------------- SETUP PAGE ----------------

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
            background: #edf5ef;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            padding: 20px;
            color: #244536;
        }

        .card {
            background: #ffffff;
            padding: 45px 35px;
            border-radius: 20px;
            border: 1px solid #d5e6da;
            width: 400px;
            max-width: 100%;
            text-align: center;
            box-shadow: 0 10px 30px rgba(36,69,54,0.10);
        }

        h2 {
            margin: 0 0 10px;
            font-size: 26px;
            text-transform: uppercase;
            color: #244536;
            letter-spacing: 1px;
        }

        p.subtitle {
            color: #62786c;
            font-size: 14px;
            margin-bottom: 25px;
        }

        input {
            width: 100%;
            padding: 14px;
            margin: 10px 0;
            background: #fbfdfb;
            border: 1px solid #cbded0;
            border-radius: 10px;
            color: #244536;
            font-size: 15px;
            outline: none;
            text-align: center;
        }

        button {
            width: 100%;
            padding: 14px;
            margin-top: 20px;
            background: #438765;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-weight: 700;
            text-transform: uppercase;
            font-size: 14px;
            letter-spacing: 1px;
            cursor: pointer;
            transition: background 0.3s;
        }

        button:hover { background: #326c4e; }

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
        <p class="subtitle">
            Enter a designation for your automated prototype system.
        </p>

        {% if error %}
        <div class="error-msg">{{ error }}</div>
        {% endif %}

        <form method="POST" action="/setup-system">
            <input
                type="text"
                name="system_name"
                placeholder="e.g., Sprout"
                required
                autocomplete="off"
            >
            <button type="submit">Initialize Prototype</button>
        </form>
    </div>
</body>
</html>
"""


# ---------------- DASHBOARD PAGE ----------------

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
            background: #edf5ef;
            color: #244536;
            min-height: 100vh;
            margin: 0;
            padding: 25px;
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #ffffff;
            padding: 20px 30px;
            border-radius: 16px;
            border: 1px solid #d5e6da;
            max-width: 950px;
            margin: 0 auto 25px;
            box-shadow: 0 4px 15px rgba(36,69,54,0.08);
        }

        .header h2 {
            margin: 0;
            font-size: 18px;
            font-weight: 700;
            color: #244536;
        }

        .header h2 span { color: #438765; }

        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            max-width: 950px;
            margin: 0 auto;
        }

        .action-card {
            background: #ffffff;
            border: 1px solid #d5e6da;
            border-radius: 16px;
            padding: 25px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 4px 15px rgba(36,69,54,0.08);
            transition: transform 0.2s;
        }

        .action-card:hover { transform: translateY(-2px); }

        .action-title {
            font-size: 18px;
            font-weight: 700;
            color: #438765;
            margin-bottom: 8px;
        }

        .action-desc {
            font-size: 13px;
            color: #62786c;
            line-height: 1.5;
            margin-bottom: 20px;
            flex-grow: 1;
        }

        .btn-action {
            width: 100%;
            padding: 14px;
            border-radius: 10px;
            border: none;
            font-size: 14px;
            font-weight: 700;
            text-transform: uppercase;
            cursor: pointer;
            transition: background 0.3s;
            letter-spacing: 0.5px;
        }

        .btn-motor { background: #438765; color: #ffffff; }
        .btn-motor:hover { background: #326c4e; }

        .btn-power { background: #d65a5a; color: #ffffff; }
        .btn-power:hover { background: #b94747; }

        .btn-live { background: #6b8878; color: #ffffff; }
        .btn-live:hover { background: #526f60; }

        .full-card {
            grid-column: 1 / -1;
            background: #ffffff;
            border: 1px solid #d5e6da;
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 15px rgba(36,69,54,0.08);
        }

        .telemetry-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }

        .telemetric-box {
            background: #f7faf7;
            border: 1px solid #e0ebe3;
            border-radius: 12px;
            padding: 15px 20px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .telemetric-label {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #62786c;
            font-weight: 700;
        }

        .telemetric-value {
            font-size: 20px;
            font-weight: 700;
            color: #244536;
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
            background-color: rgba(45,106,79,0.15);
            color: #2d6a4f;
            border: 1px solid #2d6a4f;
        }

        .off {
            background-color: rgba(217,4,41,0.10);
            color: #c34c4c;
            border: 1px solid #d65a5a;
        }

        .lcd-container {
            margin-top: 15px;
            background: #263f33;
            color: #b9e4c9;
            padding: 18px;
            border-radius: 12px;
            border: 1px solid #527a62;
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
            color: #62786c;
            text-transform: uppercase;
            font-weight: 700;
        }

        select, input[type="text"] {
            background: #ffffff;
            border: 1px solid #cbded0;
            border-radius: 8px;
            padding: 10px;
            color: #244536;
            outline: none;
            font-size: 14px;
        }

        .reconfigure-btn {
            color: #ffffff;
            background: #6b8878;
            text-decoration: none;
            font-weight: 600;
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 13px;
            transition: background 0.2s;
        }

        .reconfigure-btn:hover { background: #526f60; }

        @media (max-width: 600px) {
            body { padding: 14px; }
            .header { padding: 18px; gap: 12px; flex-wrap: wrap; }
        }
    </style>

    <script>
        let systemName = {{ system_name | tojson }};
        let refreshInterval = 2000;
        let timerId = null;

        async function fetchStatus() {
            try {
                let response = await fetch('/api/status');

                if (!response.ok) {
                    throw new Error("Status request failed: " + response.status);
                }

                let data = await response.json();

                let stateElem = document.getElementById('state');
                let stateText = String(data.state || 'off');

                stateElem.innerText = stateText;
                stateElem.className =
                    'status-badge ' +
                    (stateText.toLowerCase() === 'on' ? 'on' : 'off');

                document.getElementById('soil-val').innerText =
                    Number(data.soil_moisture || 0).toFixed(4);

                document.getElementById('temp-val').innerText =
                    Number(data.temperature || 0).toFixed(1) + " °C";

                document.getElementById('humid-val').innerText =
                    Number(data.humidity || 0).toFixed(1) + "% RH";

                document.getElementById('header-title').innerHTML =
                    `Prototype System: <span id="disp-sys-name"></span>`;

                document.getElementById('disp-sys-name').textContent =
                    systemName;

                document.getElementById('lcd').innerText =
                    data.lcd_text || "Waiting for hardware data...";

            } catch (err) {
                console.error("Error fetching status:", err);
            }
        }

        async function triggerWaterMotor() {
            let duration = prompt(
                "How many seconds would you like to hydrate your soil?",
                "5"
            );

            if (duration && !isNaN(duration) && parseInt(duration) > 0) {
                let seconds = parseInt(duration);

                await fetch('/api/device', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        action: 'ON',
                        lcd_text: `[WEB]: Motor running for up to ${seconds}s (Target: 0.4)...`
                    })
                });

                let currentSoil = 0.0;

                for (let i = 0; i < seconds; i++) {
                    await new Promise(r => setTimeout(r, 1000));

                    let res = await fetch('/api/status');
                    let data = await res.json();

                    currentSoil = data.soil_moisture || 0.0;

                    if (currentSoil >= 0.4) break;
                }

                if (currentSoil < 0.4) {
                    let keepGoing = confirm(
                        `Soil is at ${currentSoil.toFixed(4)} (below 0.4 target). Do you want to continue hydrating until it reaches 0.4?`
                    );

                    if (keepGoing) {
                        alert("Watering resumed until soil moisture reaches 0.4...");

                        await fetch('/api/device', {
                            method: 'POST',
                            headers: {'Content-Type': 'application/json'},
                            body: JSON.stringify({
                                action: 'ON',
                                lcd_text: '[WEB]: Resumed until soil reaches 0.4...'
                            })
                        });

                        while (true) {
                            await new Promise(r => setTimeout(r, 1000));

                            let checkRes = await fetch('/api/status');
                            let checkData = await checkRes.json();

                            if ((checkData.soil_moisture || 0.0) >= 0.4) break;
                        }
                    }
                }

                await fetch('/api/device', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        action: 'OFF',
                        lcd_text: 'Hydration cycle finished.'
                    })
                });

                fetchStatus();
                alert("Watering cycle complete!");
            }
        }

        async function toggleSystemPower() {
            let stateElem = document.getElementById('state');

            let newState =
                stateElem.innerText.toLowerCase() === 'on' ? 'OFF' : 'ON';

            await fetch('/api/device', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    action: newState,
                    lcd_text: `[POWER]: Toggled to ${newState}`
                })
            });

            fetchStatus();
        }

        function toggleLiveTelemetry() {
            let section = document.getElementById('telemetry-section');

            section.style.display =
                section.style.display === 'none' ? 'block' : 'none';
        }

        function updateRobotName() {
            let inputName =
                document.getElementById('robot_name_input').value.trim();

            if (inputName) {
                systemName = inputName;

                document.getElementById('disp-sys-name').innerText =
                    systemName;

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
        <h2 id="header-title">
            Prototype System:
            <span id="disp-sys-name">{{ system_name }}</span>
        </h2>

        <div>
            <a href="/setup-system" class="reconfigure-btn">
                Configure Name
            </a>
        </div>
    </div>

    <div class="dashboard-grid">

        <div class="action-card">
            <div>
                <div class="action-title">Hydrate Soil (Motor)</div>
                <div class="action-desc">
                    Engages water motor with custom duration and 0.4
                    moisture target limits.
                </div>
            </div>
            <button onclick="triggerWaterMotor()"
                    class="btn-action btn-motor">
                Start Motor
            </button>
        </div>

        <div class="action-card">
            <div>
                <div class="action-title">System On/Off</div>
                <div class="action-desc">
                    Master power control for your remote water setup.
                </div>
            </div>
            <button onclick="toggleSystemPower()"
                    class="btn-action btn-power">
                Toggle Power
            </button>
        </div>

        <div class="action-card">
            <div>
                <div class="action-title">Live Feed Screen</div>
                <div class="action-desc">
                    Toggle telemetry feed view showing real-time
                    sensor and LCD feedback.
                </div>
            </div>
            <button onclick="toggleLiveTelemetry()"
                    class="btn-action btn-live">
                Toggle Status Feed
            </button>
        </div>

        <div id="telemetry-section" class="full-card">
            <h3 style="color:#438765; margin-top:0; margin-bottom:5px;">
                Live Telemetry & Diagnostics
            </h3>

            <p style="color:#62786c; font-size:13px; margin-top:0;">
                Real-time independent status cards updating directly
                from your hardware.
            </p>

            <div class="telemetry-grid">

                <div class="telemetric-box">
                    <span class="telemetric-label">System State</span>
                    <div>
                        <span id="state" class="status-badge off">
                            Loading...
                        </span>
                    </div>
                </div>

                <div class="telemetric-box">
                    <span class="telemetric-label">Soil Moisture</span>
                    <span id="soil-val" class="telemetric-value">
                        0.0000
                    </span>
                </div>

                <div class="telemetric-box">
                    <span class="telemetric-label">Temperature</span>
                    <span id="temp-val" class="telemetric-value">
                        -- °C
                    </span>
                </div>

                <div class="telemetric-box">
                    <span class="telemetric-label">Air Humidity</span>
                    <span id="humid-val" class="telemetric-value">
                        -- % RH
                    </span>
                </div>

            </div>

            <h4 style="color:#438765; margin-top:25px; margin-bottom:10px;">
                Hardware LCD Feed Output:
            </h4>

            <div id="lcd" class="lcd-container">
                Connecting to hardware feed...
            </div>
        </div>

        <div class="full-card">
            <h3 style="color:#438765; margin-top:0;">
                System Customization
            </h3>

            <div class="custom-group">

                <div class="custom-input-box">
                    <label>Rename Prototype</label>

                    <input
                        type="text"
                        id="robot_name_input"
                        placeholder="{{ system_name }}"
                    >

                    <button
                        onclick="updateRobotName()"
                        style="margin-top:5px; padding:8px;
                        background:#438765; color:#ffffff;
                        border:none; border-radius:6px;
                        font-weight:700; cursor:pointer;"
                    >
                        Update
                    </button>
                </div>

                <div class="custom-input-box">
                    <label>Refresh Rate</label>

                    <select onchange="updatePollRate(this.value)">
                        <option value="1000">Fast (Every 1s)</option>
                        <option value="2000" selected>
                            Normal (Every 2s)
                        </option>
                        <option value="5000">Eco (Every 5s)</option>
                    </select>
                </div>

            </div>
        </div>

    </div>
</body>
</html>
"""


# ---------------- DATABASE ----------------

def get_db_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_config (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                water_system_name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                device_state TEXT NOT NULL,
                soil_moisture REAL DEFAULT 0.0,
                temperature REAL DEFAULT 0.0,
                humidity REAL DEFAULT 0.0,
                lcd_text TEXT NOT NULL
            )
        """)

        cursor.execute("PRAGMA table_info(telemetry)")
        columns = [column[1] for column in cursor.fetchall()]

        if "humidity" not in columns:
            cursor.execute(
                "ALTER TABLE telemetry ADD COLUMN humidity REAL DEFAULT 0.0"
            )

        cursor.execute("""
            INSERT OR IGNORE INTO system_config
            (id, water_system_name)
            VALUES (1, 'Sprout')
        """)

        # Change the previous default name to Sprout, but preserve
        # any custom name that has already been saved.
        cursor.execute("""
            UPDATE system_config
            SET water_system_name = 'Sprout'
            WHERE id = 1
            AND water_system_name = 'Biodiversity Prototype Alpha'
        """)

        cursor.execute("""
            INSERT OR IGNORE INTO telemetry
            (id, device_state, soil_moisture, temperature, humidity, lcd_text)
            VALUES (
                1,
                'off',
                0.0,
                0.0,
                0.0,
                'System Initializing...\\nWaiting for Raspberry Pi connection...'
            )
        """)

        conn.commit()
        conn.close()

    except Exception as e:
        print("Database Initialization Error:", e)


init_db()


# ---------------- WEBSITE ROUTES ----------------

@app.route("/")
def home():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT water_system_name FROM system_config WHERE id = 1"
        )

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
        system_name = request.form.get("system_name", "").strip()

        if not system_name:
            return render_template_string(
                SETUP_HTML,
                error="Water system name is required"
            )

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE system_config
                SET water_system_name = ?
                WHERE id = 1
                """,
                (system_name,)
            )

            conn.commit()
            conn.close()

            return redirect(url_for("dashboard"))

        except Exception as e:
            return render_template_string(
                SETUP_HTML,
                error=f"Database Error: {e}"
            )

    return render_template_string(SETUP_HTML, error=None)


@app.route("/dashboard")
def dashboard():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT water_system_name FROM system_config WHERE id = 1"
        )

        config = cursor.fetchone()
        conn.close()

        if not config or not config["water_system_name"]:
            return redirect(url_for("setup_system"))

        return render_template_string(
            DASHBOARD_HTML,
            system_name=config["water_system_name"]
        )

    except Exception:
        return redirect(url_for("setup_system"))


# ---------------- REAL-TIME API ----------------

@app.route("/api/status", methods=["GET"])
def get_status():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                device_state,
                soil_moisture,
                temperature,
                humidity,
                lcd_text
            FROM telemetry
            WHERE id = 1
        """)

        row = cursor.fetchone()
        conn.close()

        if row:
            state = str(row["device_state"]).strip().lower()

            return jsonify(
                state=state,
                pump=state in ("on", "true", "1"),
                soil_moisture=row["soil_moisture"],
                temperature=row["temperature"],
                humidity=row["humidity"],
                lcd_text=row["lcd_text"]
            )

        return jsonify(
            state="off",
            pump=False,
            soil_moisture=0.0,
            temperature=0.0,
            humidity=0.0,
            lcd_text="System Initializing..."
        )

    except Exception as e:
        return jsonify(
            error=str(e)
        ), 500


@app.route("/api/device", methods=["POST"])
def control_device():
    data = request.get_json(silent=True) or {}

    new_state = data.get("action")

    # Accept both the old website field and the hardware field.
    new_soil = data.get("soil_moisture", data.get("soil"))

    new_temp = data.get("temperature")
    new_humidity = data.get("humidity")
    new_lcd = data.get("lcd_text")

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        updates = []
        values = []

        if new_state is not None:
            updates.append("device_state = ?")
            values.append(str(new_state).lower())

        if new_soil is not None:
            updates.append("soil_moisture = ?")
            values.append(float(new_soil))

        if new_temp is not None:
            updates.append("temperature = ?")
            values.append(float(new_temp))

        if new_humidity is not None:
            updates.append("humidity = ?")
            values.append(float(new_humidity))

        if new_lcd is not None:
            updates.append("lcd_text = ?")
            values.append(str(new_lcd))

        elif any(value is not None for value in (
            new_soil, new_temp, new_humidity
        )):
            current = []

            if new_temp is not None:
                current.append(
                    f"Temperature: {float(new_temp):.2f} C"
                )

            if new_humidity is not None:
                current.append(
                    f"Air Humid: {float(new_humidity):.2f}%"
                )

            if new_soil is not None:
                current.append(
                    f"Soil Moisture: {float(new_soil):.4f}"
                )

            updates.append("lcd_text = ?")
            values.append("\\n".join(current))

        if updates:
            cursor.execute(
                "UPDATE telemetry SET " +
                ", ".join(updates) +
                " WHERE id = 1",
                values
            )

        conn.commit()

        cursor.execute("""
            SELECT
                device_state,
                soil_moisture,
                temperature,
                humidity,
                lcd_text
            FROM telemetry
            WHERE id = 1
        """)

        row = cursor.fetchone()
        conn.close()

        if row:
            state = str(row["device_state"]).strip().lower()

            return jsonify(
                state=state,
                pump=state in ("on", "true", "1"),
                soil_moisture=row["soil_moisture"],
                temperature=row["temperature"],
                humidity=row["humidity"],
                lcd_text=row["lcd_text"],
                refresh_rate=2
            )

        return jsonify(
            state="off",
            pump=False,
            soil_moisture=0.0,
            temperature=0.0,
            humidity=0.0,
            lcd_text="",
            refresh_rate=2
        )

    except Exception as e:
        return jsonify(error=str(e)), 500


# ---------------- SERVER START ----------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

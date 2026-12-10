/*
 * =========================================================================================
 * ESP32 INDUSTRIAL RECIPROCATING MOTOR CONTROLLER WITH DUAL LIMIT SWITCHES
 * MOBILE-FIRST ULTRALOW-LATENCY TOUCH CONSOLE (START & STOP ONLY)
 * =========================================================================================
 *
 * Hardware Specifications:
 *   - ESP32 Development Board (30-pin or 38-pin NodeMCU / DevKit)
 *   - L298N Dual H-Bridge Driver Module (Channel B: IN3=GPIO 18, IN4=GPIO 19, ENB=GPIO 23)
 *   - Limit Switch 1 (Backward Endstop): GPIO 26 (COM to GND, NO to GPIO 26)
 *   - Limit Switch 2 (Forward Endstop) : GPIO 27 (COM to GND, NO to GPIO 27)
 *   - Status LED                       : GPIO 2 (ESP32 Onboard LED)
 *   - Motor External Power Supply      : 6V - 12V DC (Common Ground with ESP32)
 *
 * Operational Logic:
 *   1. Initial Boot Condition: Strictly MOTOR OFF (standing by, zero movement).
 *   2. Mobile Web Console: Features ONLY TWO large thumb-friendly buttons: START and STOP.
 *   3. When START is tapped: Motor begins moving and continuously shuttles between
 *      Limit Switch 1 and Limit Switch 2.
 *   4. Automated Direction Reversal:
 *        - Moving Forward  -> hits Switch 2 -> 60ms deadtime brake -> reverses to Backward.
 *        - Moving Backward -> hits Switch 1 -> 60ms deadtime brake -> reverses to Forward.
 *   5. When STOP is tapped: Motor instantly halts and returns to OFF condition.
 *   6. Safety Interlock: If both switches are triggered at the same time, motor immediately locks.
 *
 * Wi-Fi Access Point Details:
 *   - Network Name (SSID) : ESP32-Motor-Dashboard
 *   - Password            : 12345678
 *   - Dashboard URL       : http://192.168.4.1
 * =========================================================================================
 */

#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>

// --- Wi-Fi SoftAP Configuration ---
const char* AP_SSID = "ESP32-Motor-Dashboard";
const char* AP_PASS = "12345678";

WebServer server(80);

// --- Pin Definitions (Channel B) ---
const int PIN_LIMIT_SW1 = 26;  // Endstop 1 (Backward limit)
const int PIN_LIMIT_SW2 = 27;  // Endstop 2 (Forward limit)

const int PIN_MOTOR_IN3 = 18;  // L298N IN3 (Direction 1)
const int PIN_MOTOR_IN4 = 19;  // L298N IN4 (Direction 2)
const int PIN_MOTOR_ENB = 23;  // L298N ENB (PWM Speed Control)
const int PIN_STATUS_LED = 2;  // ESP32 Onboard LED

// --- Tuning & Timing Constants ---
const int MOTOR_SPEED = 140;                  // Calibrated smooth medium PWM (0-255)
const unsigned long REVERSE_DEADTIME_MS = 60; // H-Bridge protective brake pause
const unsigned long DEBOUNCE_DELAY_MS = 30;   // Debounce filter window (ms)

// --- System State Machine ---
enum SystemState {
    STOPPED,           // Motor is OFF / Idle (Default boot condition)
    RUNNING_FORWARD,   // Moving towards Limit Switch 2
    RUNNING_BACKWARD,  // Moving towards Limit Switch 1
    EMERGENCY_STOPPED  // Hardware interlock (both switches active)
};

SystemState currentState = STOPPED;

// --- Debounce Variables ---
unsigned long lastDebounceTime1 = 0;
unsigned long lastDebounceTime2 = 0;

int lastSw1Reading = HIGH;
int sw1State = HIGH;

int lastSw2Reading = HIGH;
int sw2State = HIGH;

// --- Motor Driver Control Functions ---
void stopMotor() {
    digitalWrite(PIN_MOTOR_IN3, LOW);
    digitalWrite(PIN_MOTOR_IN4, LOW);
    analogWrite(PIN_MOTOR_ENB, 0);
    digitalWrite(PIN_STATUS_LED, LOW);
    currentState = STOPPED;
    Serial.println("[SYSTEM] Motor STOPPED (Condition: OFF)");
}

void moveForward() {
    if (currentState == RUNNING_BACKWARD) {
        digitalWrite(PIN_MOTOR_IN3, LOW);
        digitalWrite(PIN_MOTOR_IN4, LOW);
        analogWrite(PIN_MOTOR_ENB, 0);
        delay(REVERSE_DEADTIME_MS);
    }
    digitalWrite(PIN_MOTOR_IN3, HIGH);
    digitalWrite(PIN_MOTOR_IN4, LOW);
    analogWrite(PIN_MOTOR_ENB, MOTOR_SPEED);
    digitalWrite(PIN_STATUS_LED, HIGH);
    currentState = RUNNING_FORWARD;
    Serial.println("[SYSTEM] Motor Engaged: FORWARD >>>");
}

void moveBackward() {
    if (currentState == RUNNING_FORWARD) {
        digitalWrite(PIN_MOTOR_IN3, LOW);
        digitalWrite(PIN_MOTOR_IN4, LOW);
        analogWrite(PIN_MOTOR_ENB, 0);
        delay(REVERSE_DEADTIME_MS);
    }
    digitalWrite(PIN_MOTOR_IN3, LOW);
    digitalWrite(PIN_MOTOR_IN4, HIGH);
    analogWrite(PIN_MOTOR_ENB, MOTOR_SPEED);
    digitalWrite(PIN_STATUS_LED, HIGH);
    currentState = RUNNING_BACKWARD;
    Serial.println("[SYSTEM] Motor Engaged: BACKWARD <<<");
}

// --- Ultra-Responsive, Mobile-First Web Console (START & STOP ONLY) ---
const char INDEX_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="theme-color" content="#090d16">
    <title>ESP32 Motion Controller</title>
    <style>
        :root {
            --bg-base: #090d16;
            --card-surface: rgba(18, 24, 38, 0.92);
            --card-border: rgba(255, 255, 255, 0.08);
            --text-main: #f8fafc;
            --text-sub: #94a3b8;
            --text-muted: #64748b;
            --emerald: #10b981;
            --emerald-glow: rgba(16, 185, 129, 0.4);
            --sky: #0ea5e9;
            --sky-glow: rgba(14, 165, 233, 0.4);
            --rose: #ef4444;
            --rose-glow: rgba(239, 68, 68, 0.45);
            --amber: #f59e0b;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            -webkit-tap-highlight-color: transparent;
            user-select: none;
            -webkit-user-select: none;
        }

        html, body {
            height: 100%;
            height: 100dvh;
            background: radial-gradient(circle at 50% 0%, #1e293b 0%, var(--bg-base) 80%);
            color: var(--text-main);
            overflow: hidden;
            overscroll-behavior: none;
        }

        body {
            display: flex;
            align-items: center;
            justify-content: center;
            padding: max(12px, env(safe-area-inset-top)) max(12px, env(safe-area-inset-right)) max(12px, env(safe-area-inset-bottom)) max(12px, env(safe-area-inset-left));
        }

        .mobile-shell {
            width: 100%;
            max-width: 420px;
            height: 100%;
            max-height: 680px;
            background: var(--card-surface);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid var(--card-border);
            border-radius: 28px;
            padding: 22px 20px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.8), 0 0 0 1px rgba(255, 255, 255, 0.05);
        }

        /* Top Bar */
        .top-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 12px;
            border-bottom: 1px solid var(--card-border);
        }

        .brand-title {
            font-size: 1.1rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #ffffff;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .brand-title span { color: var(--sky); }

        .conn-pill {
            display: flex;
            align-items: center;
            gap: 6px;
            background: rgba(16, 185, 129, 0.12);
            color: var(--emerald);
            padding: 5px 11px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            border: 1px solid rgba(16, 185, 129, 0.3);
            transition: all 0.3s ease;
        }

        .conn-pill.offline {
            background: rgba(239, 68, 68, 0.15);
            color: var(--rose);
            border-color: rgba(239, 68, 68, 0.3);
        }

        .pulse-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: currentColor;
            box-shadow: 0 0 8px currentColor;
            animation: pulse-ring 2s infinite ease-in-out;
        }

        @keyframes pulse-ring {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.35; transform: scale(0.8); }
        }

        /* Master State Display */
        .state-panel {
            background: rgba(10, 15, 26, 0.75);
            border: 1px solid var(--card-border);
            border-radius: 20px;
            padding: 20px 16px;
            text-align: center;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.3);
        }

        .state-subhead {
            font-size: 0.7rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: var(--text-muted);
            margin-bottom: 6px;
        }

        .state-value {
            font-size: 1.35rem;
            font-weight: 900;
            letter-spacing: 0.02em;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            transition: all 0.25s ease;
        }

        .st-stopped { color: var(--rose); text-shadow: 0 0 22px var(--rose-glow); }
        .st-running { color: var(--emerald); text-shadow: 0 0 22px var(--emerald-glow); }
        .st-emergency { color: var(--amber); text-shadow: 0 0 22px rgba(245, 158, 11, 0.5); }

        /* Mobile Thumb Buttons (START and STOP ONLY) */
        .btn-zone {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14px;
            margin: 6px 0;
        }

        .touch-btn {
            position: relative;
            border: none;
            border-radius: 20px;
            height: 94px;
            font-size: 1.35rem;
            font-weight: 900;
            letter-spacing: 0.05em;
            cursor: pointer;
            touch-action: manipulation;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 8px;
            transition: transform 0.1s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.2s, filter 0.15s;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.4);
        }

        .touch-btn:active {
            transform: scale(0.95) translateY(3px);
            filter: brightness(1.2);
        }

        .touch-btn svg {
            width: 32px;
            height: 32px;
            filter: drop-shadow(0 2px 4px rgba(0,0,0,0.3));
        }

        .btn-start {
            background: linear-gradient(145deg, #10b981 0%, #059669 50%, #047857 100%);
            color: #ffffff;
            border: 1px solid rgba(16, 185, 129, 0.5);
            box-shadow: 0 12px 28px rgba(16, 185, 129, 0.35);
        }

        .btn-stop {
            background: linear-gradient(145deg, #ef4444 0%, #dc2626 50%, #991b1b 100%);
            color: #ffffff;
            border: 1px solid rgba(239, 68, 68, 0.5);
            box-shadow: 0 12px 28px rgba(239, 68, 68, 0.35);
        }

        /* Endstops Status Panel */
        .endstop-card {
            background: rgba(10, 15, 26, 0.6);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 14px 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .endstop-header {
            font-size: 0.68rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--text-muted);
        }

        .sensor-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 0.86rem;
            color: var(--text-sub);
        }

        .sensor-badge {
            display: flex;
            align-items: center;
            gap: 5px;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            transition: all 0.2s ease;
        }

        .badge-clear {
            background: rgba(148, 163, 184, 0.12);
            color: #94a3b8;
            border: 1px solid rgba(148, 163, 184, 0.2);
        }

        .badge-hit {
            background: rgba(239, 68, 68, 0.2);
            color: #f87171;
            border: 1px solid rgba(239, 68, 68, 0.45);
            box-shadow: 0 0 12px rgba(239, 68, 68, 0.35);
        }

        /* Footer Info */
        .bottom-info {
            text-align: center;
            font-size: 0.72rem;
            color: var(--text-muted);
            line-height: 1.4;
        }
    </style>
</head>
<body>
    <div class="mobile-shell">
        <!-- Top Header Bar -->
        <div class="top-bar">
            <div class="brand-title">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#0ea5e9" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>
                <span>MOTION</span> CONSOLE
            </div>
            <div id="connPill" class="conn-pill">
                <div class="pulse-dot"></div>
                <span id="connText">ONLINE</span>
            </div>
        </div>

        <!-- Master State Card -->
        <div class="state-panel">
            <div class="state-subhead">System Operational State</div>
            <div id="stateBadge" class="state-value st-stopped">
                <svg id="stateIcon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>
                <span id="stateText">MOTOR STOPPED</span>
            </div>
        </div>

        <!-- ONLY TWO BUTTONS: START and STOP -->
        <div class="btn-zone">
            <button class="touch-btn btn-start" onclick="sendCmd('start')">
                <svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 4 20 12 6 20 6 4"></polygon></svg>
                <span>START</span>
            </button>

            <button class="touch-btn btn-stop" onclick="sendCmd('stop')">
                <svg viewBox="0 0 24 24" fill="currentColor"><rect x="5" y="5" width="14" height="14" rx="2"></rect></svg>
                <span>STOP</span>
            </button>
        </div>

        <!-- Hardware Limit Switches (Endstops) -->
        <div class="endstop-card">
            <div class="endstop-header">Hardware Endstops Status</div>
            <div class="sensor-item">
                <span>Switch 1 (Backward Limit - GPIO 26)</span>
                <span id="sw1Badge" class="sensor-badge badge-clear">CLEAR</span>
            </div>
            <div class="sensor-item">
                <span>Switch 2 (Forward Limit - GPIO 27)</span>
                <span id="sw2Badge" class="sensor-badge badge-clear">CLEAR</span>
            </div>
        </div>

        <!-- Mobile System Footer -->
        <div class="bottom-info">
            ESP32 Reciprocating Shuttle &bull; 192.168.4.1<br/>
            Auto Reversal &bull; 60ms Transistor Deadtime Brake
        </div>
    </div>

    <script>
        // Haptic Vibration Feedback for Mobile Phones
        function triggerHaptic(duration = 35) {
            if (window.navigator && window.navigator.vibrate) {
                window.navigator.vibrate(duration);
            }
        }

        // Send Command to ESP32
        function sendCmd(action) {
            triggerHaptic(45);
            fetch('/api/control?action=' + action).catch(() => {});
        }

        let failCount = 0;

        // Real-Time Telemetry Polling (Every 200ms)
        function pollTelemetry() {
            fetch('/api/status')
                .then(res => {
                    if (!res.ok) throw new Error();
                    return res.json();
                })
                .then(data => {
                    failCount = 0;
                    document.getElementById('connPill').className = 'conn-pill';
                    document.getElementById('connText').innerText = 'ONLINE';

                    const badge = document.getElementById('stateBadge');
                    const text = document.getElementById('stateText');
                    const icon = document.getElementById('stateIcon');

                    if (data.state === 'FORWARD') {
                        badge.className = 'state-value st-running';
                        text.innerText = 'FORWARD ACTIVE';
                        icon.innerHTML = '<polygon points="5 3 19 12 5 21 5 3" fill="currentColor"></polygon>';
                    } else if (data.state === 'BACKWARD') {
                        badge.className = 'state-value st-running';
                        text.innerText = 'BACKWARD ACTIVE';
                        icon.innerHTML = '<polygon points="19 21 5 12 19 3 19 21" fill="currentColor"></polygon>';
                    } else if (data.state === 'EMERGENCY_STOPPED') {
                        badge.className = 'state-value st-emergency';
                        text.innerText = 'INTERLOCK STOP';
                        icon.innerHTML = '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>';
                    } else {
                        badge.className = 'state-value st-stopped';
                        text.innerText = 'MOTOR STOPPED';
                        icon.innerHTML = '<circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line>';
                    }

                    // Update Switch 1 (GPIO 26)
                    const sw1 = document.getElementById('sw1Badge');
                    if (data.sw1 === 1) {
                        sw1.className = 'sensor-badge badge-hit';
                        sw1.innerText = 'ENGAGED';
                    } else {
                        sw1.className = 'sensor-badge badge-clear';
                        sw1.innerText = 'CLEAR';
                    }

                    // Update Switch 2 (GPIO 27)
                    const sw2 = document.getElementById('sw2Badge');
                    if (data.sw2 === 1) {
                        sw2.className = 'sensor-badge badge-hit';
                        sw2.innerText = 'ENGAGED';
                    } else {
                        sw2.className = 'sensor-badge badge-clear';
                        sw2.innerText = 'CLEAR';
                    }
                })
                .catch(() => {
                    failCount++;
                    if (failCount > 3) {
                        document.getElementById('connPill').className = 'conn-pill offline';
                        document.getElementById('connText').innerText = 'OFFLINE';
                    }
                });
        }

        setInterval(pollTelemetry, 200);
        pollTelemetry();
    </script>
</body>
</html>
)rawliteral";

// --- Web Server Route Handlers ---
void handleRoot() {
    server.send(200, "text/html", INDEX_HTML);
}

void handleStatusApi() {
    String stateStr = "STOPPED";
    if (currentState == RUNNING_FORWARD) stateStr = "FORWARD";
    else if (currentState == RUNNING_BACKWARD) stateStr = "BACKWARD";
    else if (currentState == EMERGENCY_STOPPED) stateStr = "EMERGENCY_STOPPED";

    int sw1Val = (sw1State == LOW) ? 1 : 0;
    int sw2Val = (sw2State == LOW) ? 1 : 0;

    String json = "{";
    json += "\"state\":\"" + stateStr + "\",";
    json += "\"sw1\":" + String(sw1Val) + ",";
    json += "\"sw2\":" + String(sw2Val);
    json += "}";

    server.send(200, "application/json", json);
}

void handleControlApi() {
    if (server.hasArg("action")) {
        String action = server.arg("action");
        if (action == "start") {
            Serial.println("[COMMAND] Web request: START MOTOR");
            moveForward();
        } else if (action == "stop") {
            Serial.println("[COMMAND] Web request: STOP MOTOR");
            stopMotor();
        }
    }
    server.send(200, "text/plain", "OK");
}

void setup() {
    Serial.begin(115200);
    delay(500);

    Serial.println("\n==========================================================");
    Serial.println("  ESP32 Mobile Motion Console: START & STOP Web Console   ");
    Serial.println("==========================================================");

    // Configure limit switches with internal pull-ups
    pinMode(PIN_LIMIT_SW1, INPUT_PULLUP);
    pinMode(PIN_LIMIT_SW2, INPUT_PULLUP);

    // Configure motor control and status LED pins
    pinMode(PIN_MOTOR_IN3, OUTPUT);
    pinMode(PIN_MOTOR_IN4, OUTPUT);
    pinMode(PIN_MOTOR_ENB, OUTPUT);
    pinMode(PIN_STATUS_LED, OUTPUT);

    // Initial Condition: Motor is strictly in OFF / STOPPED condition
    stopMotor();
    Serial.println("[INIT] Boot state established: MOTOR IS OFF (Standby)");

    // --- Start Wi-Fi Access Point ---
    WiFi.mode(WIFI_AP);
    WiFi.softAP(AP_SSID, AP_PASS);

    Serial.print("[WIFI] Access Point Active: ");
    Serial.println(AP_SSID);
    Serial.print("[WIFI] Mobile Console URL : http://");
    Serial.println(WiFi.softAPIP());

    // --- Configure Web Server Routes ---
    server.on("/", HTTP_GET, handleRoot);
    server.on("/api/status", HTTP_GET, handleStatusApi);
    server.on("/api/control", HTTP_GET, handleControlApi);
    server.begin();
    Serial.println("[HTTP] Mobile Motion Console Web Server active on port 80");
}

void loop() {
    // Process incoming client HTTP requests
    server.handleClient();

    // Debounce Limit Switch 1 (GPIO 26)
    int readSw1 = digitalRead(PIN_LIMIT_SW1);
    int readSw2 = digitalRead(PIN_LIMIT_SW2);

    bool sw1JustPressed = false;
    bool sw2JustPressed = false;

    if (readSw1 != lastSw1Reading) {
        lastDebounceTime1 = millis();
    }
    if ((millis() - lastDebounceTime1) > DEBOUNCE_DELAY_MS) {
        if (readSw1 != sw1State) {
            sw1State = readSw1;
            if (sw1State == LOW) sw1JustPressed = true;
        }
    }
    lastSw1Reading = readSw1;

    // Debounce Limit Switch 2 (GPIO 27)
    if (readSw2 != lastSw2Reading) {
        lastDebounceTime2 = millis();
    }
    if ((millis() - lastDebounceTime2) > DEBOUNCE_DELAY_MS) {
        if (readSw2 != sw2State) {
            sw2State = readSw2;
            if (sw2State == LOW) sw2JustPressed = true;
        }
    }
    lastSw2Reading = readSw2;

    bool sw1Active = (sw1State == LOW);
    bool sw2Active = (sw2State == LOW);

    // --- Safety Interlock (Both switches active simultaneously) ---
    if (sw1Active && sw2Active) {
        if (currentState != EMERGENCY_STOPPED) {
            stopMotor();
            currentState = EMERGENCY_STOPPED;
            Serial.println("[EMERGENCY INTERLOCK] Both switches engaged! Motor locked.");
        }
        return;
    }

    // Reset from interlock once both switches are released/cleared
    if (currentState == EMERGENCY_STOPPED && !sw1Active && !sw2Active) {
        currentState = STOPPED;
        Serial.println("[INTERLOCK CLEARED] System returned to standby STOPPED state.");
    }

    // --- Automatic Reversal Logic (Only active when motor is running) ---
    if (currentState == RUNNING_FORWARD && (sw2JustPressed || sw2Active)) {
        Serial.println("[ENDSTOP 2 HIT] Automatically reversing to BACKWARD <<<");
        moveBackward();
    } 
    else if (currentState == RUNNING_BACKWARD && (sw1JustPressed || sw1Active)) {
        Serial.println("[ENDSTOP 1 HIT] Automatically reversing to FORWARD >>>");
        moveForward();
    }

    delay(2);
}

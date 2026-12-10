/*
 * Limit Switch Diagnostic & Test Utility for ESP32
 * 
 * Purpose:
 *   Verify limit switch wiring and contact triggering safely WITHOUT running the motor.
 * 
 * Pins:
 *   - Switch 1 (Forward Endstop): GPIO 26 -> COM to GND, NO to GPIO 26
 *   - Switch 2 (Backward Endstop): GPIO 27 -> COM to GND, NO to GPIO 27
 *   - Onboard LED: GPIO 2 (lights up when ANY switch is pressed)
 * 
 * Expected Readings:
 *   - Switch RELEASED / UNPRESSED : HIGH (1) (via internal pull-up)
 *   - Switch PRESSED / TRIGGERED  : LOW  (0) (pulled to GND)
 */

#include <Arduino.h>

const int PIN_SW1 = 26;
const int PIN_SW2 = 27;
const int PIN_LED = 2; // Onboard LED on most ESP32 boards

int lastSw1 = -1;
int lastSw2 = -1;
unsigned long lastHeartbeat = 0;

void setup() {
    Serial.begin(115200);
    delay(500);

    Serial.println("\n==================================================");
    Serial.println("       ESP32 LIMIT SWITCH DIAGNOSTIC TEST        ");
    Serial.println("==================================================");
    Serial.println("Wiring Check:");
    Serial.println(" - Switch 1: Connect COM to GND, NO to GPIO 26");
    Serial.println(" - Switch 2: Connect COM to GND, NO to GPIO 27");
    Serial.println("--------------------------------------------------");
    Serial.println("Press each switch to verify signal response...");
    Serial.println();

    pinMode(PIN_SW1, INPUT_PULLUP);
    pinMode(PIN_SW2, INPUT_PULLUP);
    pinMode(PIN_LED, OUTPUT);
    digitalWrite(PIN_LED, LOW);
}

void loop() {
    int sw1 = digitalRead(PIN_SW1);
    int sw2 = digitalRead(PIN_SW2);

    // Turn LED ON if either switch is pressed (LOW = pressed)
    if (sw1 == LOW || sw2 == LOW) {
        digitalWrite(PIN_LED, HIGH);
    } else {
        digitalWrite(PIN_LED, LOW);
    }

    // Instant reporting when a state change occurs
    if (sw1 != lastSw1) {
        if (sw1 == LOW) {
            Serial.println(">>> [SWITCH 1 - GPIO 26] PRESSED / TRIGGERED (Signal: LOW)");
        } else {
            Serial.println("--- [SWITCH 1 - GPIO 26] RELEASED (Signal: HIGH)");
        }
        lastSw1 = sw1;
    }

    if (sw2 != lastSw2) {
        if (sw2 == LOW) {
            Serial.println(">>> [SWITCH 2 - GPIO 27] PRESSED / TRIGGERED (Signal: LOW)");
        } else {
            Serial.println("--- [SWITCH 2 - GPIO 27] RELEASED (Signal: HIGH)");
        }
        lastSw2 = sw2;
    }

    // Heartbeat status report every 1.5 seconds
    if (millis() - lastHeartbeat >= 1500) {
        lastHeartbeat = millis();
        Serial.printf("[STATUS] SW1 (GPIO 26): %s | SW2 (GPIO 27): %s\n",
                      (sw1 == LOW) ? "PRESSED [OK]" : "OPEN",
                      (sw2 == LOW) ? "PRESSED [OK]" : "OPEN");
    }

    delay(10);
}

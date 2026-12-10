# ESP32 Reciprocating Linear Actuator & Limit-Switch Controller

[![Platform: ESP32](https://img.shields.io/badge/Platform-ESP32-E7352C?style=flat-square&logo=espressif&logoColor=white)](https://github.com/ALWINTR/ESP32-Limit-Switch-Motor-Control)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

Industrial-style bidirectional DC motor shuttle controller built on **ESP32 + L298N H-Bridge**, featuring **dual mechanical endstop limit switches**, hardware-protective `60 ms` H-bridge reversal deadtime, simultaneous-fault interlock, and a mobile SoftAP web console (`http://192.168.4.1`).

## Hardware Pinout

| Signal | ESP32 GPIO | Notes |
| :--- | :--- | :--- |
| Limit Switch 1 / 2 (`NO` to GPIO, `COM` to GND) | `GPIO 26` / `27` | 30 ms debounce + dual-press interlock |
| L298N Direction (`IN3` / `IN4`) | `GPIO 18` / `19` | Forward / reverse shuttle control |
| L298N Speed (`ENB`) | `GPIO 23` | Calibrated `140 / 255` PWM drive |

Includes standalone `limit_switch_test.ino`, full firmware `esp32_motor_limit_switches.ino`, and `ESP32_Motor_Limit_Switches_Documentation.pdf`.

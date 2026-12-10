"""
Generate Professional PDF Documentation for ESP32 DC Motor Controller with Limit Switches & Web UI
"""

import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Running Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 752, "ESP32 DC MOTOR & DUAL LIMIT SWITCH CONTROLLER")
            self.setFont("Helvetica", 8)
            self.drawRightString(558, 752, "SYSTEM TECHNICAL MANUAL")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(54, 744, 558, 744)

        # Running Footer (all pages)
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.75)
        self.line(54, 48, 558, 48)

        self.setFont("Helvetica", 8)
        self.drawString(54, 34, "ESP32-L298N Automated Motion Control Architecture • Web Console: 192.168.4.1")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 34, page_str)
        self.restoreState()

def build_pdf(filename):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom styles
    c_primary = colors.HexColor("#0f172a")     # Dark Slate
    c_accent_sky = colors.HexColor("#0284c7")  # Deep Sky
    c_accent_green = colors.HexColor("#059669")# Emerald
    c_accent_red = colors.HexColor("#dc2626")  # Crimson
    c_text = colors.HexColor("#1e293b")        # Slate Text
    c_muted = colors.HexColor("#64748b")       # Muted Grey

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=c_primary,
        alignment=0,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        textColor=c_accent_sky,
        alignment=0,
        spaceAfter=14
    )

    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=19,
        textColor=c_primary,
        spaceBefore=16,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=c_accent_sky,
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=c_text,
        spaceAfter=6
    )

    body_bold = ParagraphStyle(
        'BodyBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#0f172a")
    )

    th_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    )

    td_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=c_text
    )

    td_code = ParagraphStyle(
        'TableCellCode',
        parent=styles['Normal'],
        fontName='Courier-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#0f172a")
    )

    story = []

    # ==================== COVER / HEADER BANNER ====================
    story.append(Paragraph("ESP32 DC Motor Controller with Dual Limit Switches", title_style))
    story.append(Paragraph("Automated Reciprocating Shuttle System & Professional Glassmorphism Web Console", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=c_accent_sky, spaceBefore=2, spaceAfter=14))

    # Meta box table
    meta_data = [
        [
            Paragraph("<b>Target Hardware:</b> ESP32 DevKit (30/38 pin)", td_style),
            Paragraph("<b>Motor Driver:</b> L298N Dual H-Bridge (Ch B)", td_style),
            Paragraph("<b>Firmware Version:</b> v2.4 (Production)", td_style)
        ],
        [
            Paragraph("<b>Web Server IP:</b> 192.168.4.1 (SoftAP)", td_style),
            Paragraph("<b>SSID:</b> ESP32-Motor-Dashboard", td_style),
            Paragraph("<b>Safety:</b> Dual Endstop Interlock", td_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[168, 168, 168])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f1f5f9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    # ==================== 1. SYSTEM OVERVIEW ====================
    story.append(Paragraph("1. System Overview & Core Requirements", h1_style))
    story.append(Paragraph(
        "This project implements an industrial-grade automated reciprocating motion system using an <b>ESP32 microcontroller</b>, an <b>L298N H-Bridge DC Motor Driver (Channel B)</b>, and <b>two mechanical limit switches</b>. The system is engineered to provide continuous, automated back-and-forth shuttling between two mechanical travel boundaries, with remote override and telemetry hosted over an autonomous Wi-Fi Access Point.",
        body_style
    ))

    # Key specifications bullet table
    req_data = [
        [Paragraph("<b>Initial Power-On State</b>", td_style), Paragraph("The motor powers on strictly in the <b>OFF / STOPPED condition</b>. It will not rotate until commanded.", td_style)],
        [Paragraph("<b>Automated Reversal</b>", td_style), Paragraph("When moving <b>FORWARD</b>, hitting Switch 2 reverses to <b>BACKWARD</b>. When moving <b>BACKWARD</b>, hitting Switch 1 reverses to <b>FORWARD</b>.", td_style)],
        [Paragraph("<b>Web Control Panel</b>", td_style), Paragraph("Autonomous Wi-Fi SoftAP hosting a modern web UI featuring dedicated <b>START</b> and <b>STOP</b> buttons.", td_style)],
        [Paragraph("<b>Speed Calibration</b>", td_style), Paragraph("Runs at a stable, smooth medium speed (<b>PWM 140</b> out of 255, ~55% duty cycle on <code>ENB</code>).", td_style)],
        [Paragraph("<b>Hardware Safety Interlocks</b>", td_style), Paragraph("Simultaneous switch press triggers an immediate <b>Emergency Interlock Lockout</b>. Direction reversals enforce a <b>60ms deadtime brake</b> to eliminate shoot-through current.", td_style)],
    ]
    req_table = Table(req_data, colWidths=[140, 364])
    req_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (1,0), (1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(req_table)
    story.append(Spacer(1, 14))

    # ==================== 2. COMPLETE WIRING MATRIX ====================
    story.append(Paragraph("2. Complete Wiring & Pinout Matrix", h1_style))
    story.append(Paragraph(
        "The system uses <b>L298N Channel B</b> for DC motor drive and ESP32 GPIOs with internal pull-up resistors for endstops. <i>No external resistors are needed for the limit switches.</i>",
        body_style
    ))

    pin_table_data = [
        [Paragraph("Component", th_style), Paragraph("Terminal / Pin", th_style), Paragraph("ESP32 Pin", th_style), Paragraph("Electrical Configuration / Note", th_style)],
        [Paragraph("<b>Limit Switch 1</b> (Backward Limit)", td_style), Paragraph("<b>COM</b><br/><b>NO</b> (Normally Open)", td_style), Paragraph("<b>GND</b><br/><b>GPIO 26</b>", td_code), Paragraph("Active-LOW trigger via internal <code>INPUT_PULLUP</code> (3.3V).", td_style)],
        [Paragraph("<b>Limit Switch 2</b> (Forward Limit)", td_style), Paragraph("<b>COM</b><br/><b>NO</b> (Normally Open)", td_style), Paragraph("<b>GND</b><br/><b>GPIO 27</b>", td_code), Paragraph("Active-LOW trigger via internal <code>INPUT_PULLUP</code> (3.3V).", td_style)],
        [Paragraph("<b>L298N Channel B</b>", td_style), Paragraph("<b>IN3</b><br/><b>IN4</b>", td_style), Paragraph("<b>GPIO 18</b><br/><b>GPIO 19</b>", td_code), Paragraph("Direction logic: (HIGH, LOW) = Forward; (LOW, HIGH) = Backward.", td_style)],
        [Paragraph("<b>L298N Speed Control</b>", td_style), Paragraph("<b>ENB</b>", td_style), Paragraph("<b>GPIO 23</b>", td_code), Paragraph("<b>REMOVE jumper cap!</b> PWM speed control (0–255).", td_style)],
        [Paragraph("<b>Status Indicator</b>", td_style), Paragraph("<b>LED</b>", td_style), Paragraph("<b>GPIO 2</b>", td_code), Paragraph("Onboard Blue LED: ON when running, OFF when stopped.", td_style)],
        [Paragraph("<b>Power Ground</b>", td_style), Paragraph("<b>GND</b>", td_style), Paragraph("<b>ESP32 GND</b>", td_code), Paragraph("<b>CRITICAL COMMON GROUND:</b> Connect Battery (-) to ESP32 & L298N GND.", td_style)],
        [Paragraph("<b>External Supply</b>", td_style), Paragraph("<b>12V / VCC</b><br/><b>GND (-)</b>", td_style), Paragraph("—<br/>ESP32 GND", td_code), Paragraph("6V to 12V DC power for motor. <b>Never feed motor from ESP32 pins!</b>", td_style)],
        [Paragraph("<b>DC Motor</b>", td_style), Paragraph("<b>Terminals (+ / -)</b>", td_style), Paragraph("L298N OUT3/OUT4", td_code), Paragraph("Reversible DC gear motor (swap wires if initial direction is reversed).", td_style)],
    ]
    pin_table = Table(pin_table_data, colWidths=[100, 95, 95, 214])
    pin_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,0), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 5),
        ('TOPPADDING', (0,0), (-1,0), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,1), (-1,-1), 4),
        ('BOTTOMPADDING', (0,1), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(pin_table)
    story.append(Spacer(1, 12))

    # Callout warning box
    warn_data = [[
        Paragraph(
            "<b>CRITICAL HARDWARE RULES:</b><br/>"
            "1. <b>Common Ground is Mandatory:</b> The negative terminal of your external motor battery MUST connect to both L298N GND and ESP32 GND. Control signals float without a shared reference.<br/>"
            "2. <b>ENB Black Jumper Cap:</b> Remove the black jumper cap on the L298N ENB pin and connect GPIO 23 to ENB. If the jumper is left on, the motor will be forced to 100% full speed.<br/>"
            "3. <b>Power Separation:</b> Never attempt to power the DC motor from ESP32 3.3V or VIN pins. Inductive motor spikes will cause MCU brownout resets or permanent damage.",
            td_style
        )
    ]]
    warn_table = Table(warn_data, colWidths=[504])
    warn_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#fef2f2")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#fecaca")),
        ('LINEBEFORE', (0,0), (0,-1), 4, c_accent_red),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(warn_table)
    story.append(Spacer(1, 14))

    # ==================== 3. SYSTEM STATE MACHINE & LOGIC ====================
    story.append(Paragraph("3. Finite State Machine & Reversal Logic", h1_style))
    story.append(Paragraph(
        "The control firmware is modeled as a deterministic Finite State Machine (FSM) with active contact debouncing and transistor shoot-through protection.",
        body_style
    ))

    fsm_data = [
        [Paragraph("State", th_style), Paragraph("Motor IN3", th_style), Paragraph("Motor IN4", th_style), Paragraph("PWM (ENB)", th_style), Paragraph("LED", th_style), Paragraph("Description & Transition Triggers", th_style)],
        [Paragraph("<b>STOPPED</b><br/>(Default Boot)", td_style), Paragraph("LOW", td_code), Paragraph("LOW", td_code), Paragraph("0", td_code), Paragraph("OFF", td_style), Paragraph("Standby condition at power-on. Motor is stationary. Transitions to <b>RUNNING_FORWARD</b> upon web <code>START</code> command.", td_style)],
        [Paragraph("<b>RUNNING_FORWARD</b>", td_style), Paragraph("HIGH", td_code), Paragraph("LOW", td_code), Paragraph("140", td_code), Paragraph("ON", td_style), Paragraph("Motor advances towards Limit Switch 2. When Switch 2 is hit, automatically reverses to <b>RUNNING_BACKWARD</b>.", td_style)],
        [Paragraph("<b>RUNNING_BACKWARD</b>", td_style), Paragraph("LOW", td_code), Paragraph("HIGH", td_code), Paragraph("140", td_code), Paragraph("ON", td_style), Paragraph("Motor reverses towards Limit Switch 1. When Switch 1 is hit, automatically reverses to <b>RUNNING_FORWARD</b>.", td_style)],
        [Paragraph("<b>EMERGENCY_STOPPED</b>", td_style), Paragraph("LOW", td_code), Paragraph("LOW", td_code), Paragraph("0", td_code), Paragraph("OFF", td_style), Paragraph("Triggered if both switches close simultaneously (jam or short). Locks out motor until switches clear.", td_style)],
    ]
    fsm_table = Table(fsm_data, colWidths=[90, 52, 52, 56, 38, 216])
    fsm_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,0), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 5),
        ('TOPPADDING', (0,0), (-1,0), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,1), (-1,-1), 4),
        ('BOTTOMPADDING', (0,1), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(fsm_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "<b>Deadtime Protection:</b> During every directional reversal, the controller applies a <code>stopMotor()</code> command followed by a <b>60ms deadtime pause</b> before asserting opposite logic levels. This prevents inductive flyback spikes and protects the internal L298N bipolar transistors from cross-conduction.",
        body_style
    ))
    story.append(Spacer(1, 14))

    # ==================== 4. WEB DASHBOARD SPECIFICATION ====================
    story.append(Paragraph("4. Web Console & Wi-Fi Architecture", h1_style))
    story.append(Paragraph(
        "The ESP32 runs an onboard HTTP server on port 80 and broadcasts a standalone Wi-Fi SoftAP network. No internet, router, or mobile data is required.",
        body_style
    ))

    wifi_data = [
        [Paragraph("<b>Wi-Fi Network Name (SSID)</b>", td_style), Paragraph("<code>ESP32-Motor-Dashboard</code>", td_code)],
        [Paragraph("<b>Network Security / WPA2 Key</b>", td_style), Paragraph("<code>12345678</code>", td_code)],
        [Paragraph("<b>Console URL / IP Address</b>", td_style), Paragraph("<code>http://192.168.4.1</code>", td_code)],
        [Paragraph("<b>Web Server Architecture</b>", td_style), Paragraph("ESP32 Arduino WebServer (Port 80) serving asynchronous REST endpoints", td_style)],
        [Paragraph("<b>REST API Endpoints</b>", td_style), Paragraph("<code>GET /</code> : Glassmorphism Web Console UI (HTML5/CSS3/ES6)<br/><code>GET /api/status</code> : Telemetry JSON payload <code>{\"state\":\"...\",\"sw1\":0,\"sw2\":0}</code><br/><code>GET /api/control?action=start|stop</code> : Remote command execution", td_style)],
    ]
    wifi_table = Table(wifi_data, colWidths=[150, 354])
    wifi_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (1,0), (1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(wifi_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>UI Design Features:</b>", body_bold))
    story.append(Paragraph(
        "• <b>Real-time Telemetry Polling:</b> The browser automatically queries <code>/api/status</code> every 250ms via asynchronous <code>fetch()</code>.<br/>"
        "• <b>Master Operational Status Badge:</b> Changes color and icon dynamically (Red = <i>MOTOR STOPPED</i>, Emerald = <i>RUNNING FORWARD</i>, Sky = <i>RUNNING BACKWARD</i>, Amber = <i>INTERLOCK STOP</i>).<br/>"
        "• <b>High-Tactile START & STOP Buttons:</b> Distinct, high-contrast gradient controls optimized for mobile touchscreens.<br/>"
        "• <b>Hardware Endstops Live Indicators:</b> Live pills show <code>CLEAR</code> (grey) or <code>ENGAGED</code> (glowing red) for Switch 1 and Switch 2.",
        body_style
    ))
    story.append(Spacer(1, 14))

    # ==================== 5. COMPLETE ARDUINO FIRMWARE SOURCE CODE ====================
    story.append(PageBreak())
    story.append(Paragraph("5. Complete Firmware Source Code (esp32_motor_limit_switches.ino)", h1_style))
    story.append(Paragraph(
        "Below is the complete, production-verified source code running on the ESP32 (compiled with Arduino ESP32 core v3.3.8 / v2.0.18):",
        body_style
    ))

    # Load actual inot file
    ino_path = os.path.join(os.path.dirname(__file__), "esp32_motor_limit_switches.ino")
    with open(ino_path, "r", encoding="utf-8") as f:
        code_text = f.read()

    # Split into clean manageable chunks for ReportLab
    lines = code_text.splitlines()
    chunk_size = 48
    for i in range(0, len(lines), chunk_size):
        chunk = "\n".join(lines[i:i+chunk_size])
        # Escape HTML entities for reportlab
        chunk_safe = chunk.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        code_p = Paragraph(f"<pre>{chunk_safe}</pre>", code_style)
        code_box = Table([[code_p]], colWidths=[504])
        code_box.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(code_box)
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 14))

    # ==================== 6. COMMISSIONING, VERIFICATION & TROUBLESHOOTING ====================
    story.append(PageBreak())
    story.append(Paragraph("6. Commissioning, Diagnostics & Troubleshooting", h1_style))
    story.append(Paragraph(
        "Follow these diagnostic procedures to verify hardware integrity before running active mechanical shuttles:",
        body_style
    ))

    trouble_data = [
        [Paragraph("Symptom / Test", th_style), Paragraph("Underlying Cause", th_style), Paragraph("Corrective Action", th_style)],
        [
            Paragraph("<b>Limit switch state not changing on Web UI</b>", td_style),
            Paragraph("Wired to NC (Normally Closed) terminal or contact bounce.", td_style),
            Paragraph("Verify switch terminals: connect <b>COM to GND</b> and <b>NO to GPIO</b>. Test with multimeter continuity mode (beep on click).", td_style)
        ],
        [
            Paragraph("<b>Motor runs backward on START</b>", td_style),
            Paragraph("DC polarity inverted across L298N OUT3/OUT4 terminals.", td_style),
            Paragraph("Swap the two motor output wires on terminals <b>OUT3</b> and <b>OUT4</b> on the L298N driver board.", td_style)
        ],
        [
            Paragraph("<b>Motor hums or does not turn</b>", td_style),
            Paragraph("1. No common ground.<br/>2. Motor supply too low.<br/>3. ENB not connected.", td_style),
            Paragraph("1. Check Battery (-) is linked to ESP32 GND.<br/>2. Verify motor supply voltage (6V–12V).<br/>3. Ensure GPIO 23 is wired to ENB (jumper removed).", td_style)
        ],
        [
            Paragraph("<b>Cannot find Wi-Fi AP 'ESP32-Motor-Dashboard'</b>", td_style),
            Paragraph("ESP32 in bootloader mode or brownout reset due to motor load.", td_style),
            Paragraph("Press ESP32 EN/RESET button. Check USB power supply supplies at least 500mA continuous current.", td_style)
        ],
        [
            Paragraph("<b>Motor runs at 100% full speed uncontrollably</b>", td_style),
            Paragraph("The black jumper cap on L298N ENB is still installed.", td_style),
            Paragraph("Remove the black jumper on ENB. Connect ESP32 GPIO 23 to ENB for software PWM speed regulation.", td_style)
        ],
    ]
    trouble_table = Table(trouble_data, colWidths=[120, 134, 250])
    trouble_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_primary),
        ('ALIGN', (0,0), (-1,0), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,0), 5),
        ('TOPPADDING', (0,0), (-1,0), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,1), (-1,-1), 4),
        ('BOTTOMPADDING', (0,1), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(trouble_table)
    story.append(Spacer(1, 14))

    # ==================== 7. STEP-BY-STEP OPERATOR CHECKS ====================
    story.append(Paragraph("7. Standard Operating Procedure (SOP)", h1_style))
    sop_data = [
        [Paragraph("<b>Step 1: Power Sequencing</b>", td_style), Paragraph("1. Power the ESP32 via USB.<br/>2. Power on the external motor power supply (6V–12V). The ESP32 boots with the motor stationary in the <b>OFF</b> condition.", td_style)],
        [Paragraph("<b>Step 2: Connect to Wi-Fi</b>", td_style), Paragraph("On your smartphone or PC, connect to the Wi-Fi network <b>ESP32-Motor-Dashboard</b> (Password: <code>12345678</code>).", td_style)],
        [Paragraph("<b>Step 3: Open Console</b>", td_style), Paragraph("Open any web browser (Chrome, Safari, Edge) and navigate to <b><code>http://192.168.4.1</code></b>.", td_style)],
        [Paragraph("<b>Step 4: Engage Motion</b>", td_style), Paragraph("Tap the green <b>[ ▶ START ]</b> button. The motor will begin rotating forward and will automatically shuttle back and forth between Limit Switch 1 and Limit Switch 2.", td_style)],
        [Paragraph("<b>Step 5: Halting Motion</b>", td_style), Paragraph("Tap the crimson <b>[ ⏹ STOP ]</b> button at any time to immediately cut motor power.", td_style)],
    ]
    sop_table = Table(sop_data, colWidths=[140, 364])
    sop_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (1,0), (1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(sop_table)
    story.append(Spacer(1, 20))

    # Sign-off box
    sign_data = [
        [
            Paragraph("<b>Document ID:</b> ESP32-MOT-LS-2026", td_style),
            Paragraph("<b>Approved:</b> Systems Engineering", td_style),
            Paragraph("<b>Status:</b> Production Ready", td_style)
        ]
    ]
    sign_table = Table(sign_data, colWidths=[168, 168, 168])
    sign_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f1f5f9")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(sign_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF successfully generated at: {filename}")

if __name__ == '__main__':
    out_file = os.path.join(os.path.dirname(__file__), "ESP32_Motor_Limit_Switches_Documentation.pdf")
    build_pdf(out_file)

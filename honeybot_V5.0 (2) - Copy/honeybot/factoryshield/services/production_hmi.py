"""
FactoryShield: Production HMI & Manufacturing Line Dashboard (Port 8080)
Simulates hmi-prod01.jim.corp - Production Simulation Network (Purdue Level 2/3)
Features a Futuristic 3D Digital Twin / Holographic SCADA HMI for Robotic Body Assembly
Matching industrial robotic assembly lines with live PLC telemetry, canary triggers, and SOAR alarm states.
"""
from flask import Flask, render_template_string, request, jsonify
import threading
from datetime import datetime
from factoryshield.engine.detector import detector_engine

hmi_app = Flask("production_hmi_8080")

HMI_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JIM — Robotic Body Assembly | 3D Digital Twin SCADA HMI</title>
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-base: #060b13;
            --bg-card: rgba(10, 20, 36, 0.78);
            --bg-card-border: rgba(45, 120, 200, 0.35);
            --accent-cyan: #38bdf8;
            --accent-neon-blue: #00d2ff;
            --accent-green: #22c55e;
            --accent-yellow: #eab308;
            --accent-red: #ef4444;
            --text-dim: #94a3b8;
            --text-bright: #f1f5f9;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            background-color: var(--bg-base);
            background-image: 
                radial-gradient(ellipse at 50% 20%, rgba(14, 42, 71, 0.45) 0%, transparent 70%),
                linear-gradient(rgba(0, 210, 255, 0.03) 1px, transparent 1px),
                linear-gradient(90deg, rgba(0, 210, 255, 0.03) 1px, transparent 1px);
            background-size: 100% 100%, 40px 40px, 40px 40px;
            color: var(--text-bright);
            font-family: 'Rajdhani', -apple-system, BlinkMacSystemFont, sans-serif;
            min-height: 100vh;
            padding: 1.25rem 2rem;
            overflow-x: hidden;
            position: relative;
        }

        /* Scanline Overlay Effect */
        body::after {
            content: "";
            position: fixed;
            top: 0; left: 0; width: 100%; height: 100%;
            background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%);
            background-size: 100% 4px;
            pointer-events: none;
            opacity: 0.6;
            z-index: 99;
        }

        /* Top Header */
        .top-navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--bg-card-border);
            padding-bottom: 0.8rem;
            margin-bottom: 1.2rem;
        }
        .plant-branding {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .plant-logo {
            width: 38px; height: 38px;
            border: 2px solid var(--accent-neon-blue);
            box-shadow: 0 0 15px rgba(0, 210, 255, 0.5);
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Orbitron', monospace;
            font-weight: 900;
            color: var(--accent-neon-blue);
        }
        .plant-title h1 {
            font-size: 1.4rem;
            font-family: 'Orbitron', sans-serif;
            letter-spacing: 1.5px;
            color: #fff;
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        .plant-title span {
            color: var(--accent-cyan);
            font-size: 0.85rem;
            font-family: 'Rajdhani', sans-serif;
            letter-spacing: 1px;
            font-weight: 600;
        }
        .top-actions {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .status-pill {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.35rem 0.85rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 1px;
            background: rgba(34, 197, 94, 0.15);
            border: 1px solid var(--accent-green);
            color: var(--accent-green);
        }
        .pulse-dot {
            width: 8px; height: 8px;
            background: currentColor;
            border-radius: 50%;
            box-shadow: 0 0 8px currentColor;
            animation: pulse 1.5s infinite;
        }
        @keyframes pulse {
            0% { transform: scale(0.9); opacity: 0.7; }
            50% { transform: scale(1.4); opacity: 1; }
            100% { transform: scale(0.9); opacity: 0.7; }
        }

        /* Main Viewport & 3D Stage */
        .stage-container {
            position: relative;
            width: 100%;
            height: 480px;
            background: radial-gradient(circle at 50% 65%, rgba(20, 50, 85, 0.35) 0%, rgba(6, 11, 19, 0.95) 75%);
            border: 1px solid var(--bg-card-border);
            border-radius: 16px;
            box-shadow: inset 0 0 40px rgba(0, 180, 255, 0.15), 0 10px 30px rgba(0,0,0,0.7);
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        /* Top-Left Overlay: Body Assembly & Execution Rate */
        .assembly-card {
            position: absolute;
            top: 20px;
            left: 24px;
            background: rgba(8, 18, 32, 0.85);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(56, 189, 248, 0.3);
            border-radius: 12px;
            padding: 1.2rem 1.4rem;
            width: 320px;
            z-index: 10;
            box-shadow: 0 8px 24px rgba(0,0,0,0.5);
        }
        .assembly-card h2 {
            font-family: 'Orbitron', sans-serif;
            font-size: 1.35rem;
            color: #fff;
            letter-spacing: 1px;
            margin-bottom: 0.6rem;
            text-shadow: 0 0 10px rgba(56, 189, 248, 0.6);
        }
        .assembly-card .sub-label {
            font-size: 0.95rem;
            color: var(--text-dim);
            margin-bottom: 0.8rem;
            display: block;
            font-weight: 600;
        }
        .exec-rate-bar-container {
            position: relative;
            width: 100%;
            height: 28px;
            background: #0f172a;
            border-radius: 4px;
            border: 1px solid #334155;
            display: flex;
            overflow: visible;
            margin-bottom: 0.5rem;
        }
        .bar-seg { height: 100%; }
        .seg-red { width: 40%; background: linear-gradient(90deg, #ef4444, #dc2626); }
        .seg-yellow { width: 30%; background: linear-gradient(90deg, #eab308, #ca8a04); }
        .seg-cyan { width: 28%; background: linear-gradient(90deg, #38bdf8, #0ea5e9); }
        
        .rate-cursor {
            position: absolute;
            top: -6px;
            left: 92%;
            transform: translateX(-50%);
            width: 38px;
            height: 40px;
            background: #ffffff;
            color: #0b1120;
            font-family: 'Orbitron', sans-serif;
            font-weight: 900;
            font-size: 0.95rem;
            border-radius: 5px;
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 0 15px rgba(255, 255, 255, 0.9);
            border: 2px solid #38bdf8;
            cursor: pointer;
            transition: left 0.5s ease;
        }
        .rate-scale {
            display: flex;
            justify-content: space-between;
            font-family: monospace;
            font-size: 0.75rem;
            color: var(--text-dim);
            padding: 0 2px;
        }

        /* 3D Canvas */
        #twinCanvas {
            width: 100%;
            height: 100%;
            display: block;
        }

        /* Pulsing Hotspots on 3D Assembly */
        .hotspot {
            position: absolute;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: rgba(0, 210, 255, 0.35);
            border: 2px solid #00d2ff;
            box-shadow: 0 0 15px #00d2ff, inset 0 0 8px #00d2ff;
            animation: pulseWave 2s infinite;
            cursor: pointer;
            z-index: 5;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .hotspot::after {
            content: '';
            width: 8px;
            height: 8px;
            background: #fff;
            border-radius: 50%;
        }
        .hotspot-large {
            width: 50px;
            height: 50px;
            background: radial-gradient(circle, rgba(56, 189, 248, 0.5) 0%, rgba(56, 189, 248, 0.1) 70%, transparent 100%);
            border: 2px dashed #38bdf8;
            animation: rotateRadar 6s linear infinite;
        }
        @keyframes rotateRadar {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }
        @keyframes pulseWave {
            0% { transform: scale(0.9); box-shadow: 0 0 0 0 rgba(0, 210, 255, 0.7); }
            70% { transform: scale(1.15); box-shadow: 0 0 0 16px rgba(0, 210, 255, 0); }
            100% { transform: scale(0.9); box-shadow: 0 0 0 0 rgba(0, 210, 255, 0); }
        }

        /* Tooltip */
        .hotspot-tooltip {
            position: absolute;
            background: rgba(15, 23, 42, 0.95);
            border: 1px solid var(--accent-cyan);
            border-radius: 6px;
            padding: 6px 12px;
            font-size: 0.8rem;
            color: #fff;
            white-space: nowrap;
            display: none;
            pointer-events: none;
            z-index: 20;
            box-shadow: 0 4px 15px rgba(0,0,0,0.8);
            font-family: 'Rajdhani', sans-serif;
            font-weight: 600;
        }

        /* Bottom Detail & Telemetry Panel (Matching Reference Image) */
        .bottom-panel {
            margin-top: 1.25rem;
            display: grid;
            grid-template-columns: 1.4fr 1.6fr 1fr;
            gap: 1.25rem;
        }
        .panel-box {
            background: var(--bg-card);
            border: 1px solid var(--bg-card-border);
            border-radius: 12px;
            padding: 1.25rem;
            backdrop-filter: blur(10px);
            box-shadow: 0 8px 20px rgba(0,0,0,0.4);
            position: relative;
        }

        /* Left Box: OEE & Incident Reports */
        .panel-title {
            font-family: 'Orbitron', sans-serif;
            font-size: 1.15rem;
            color: #fff;
            letter-spacing: 0.8px;
            margin-bottom: 0.4rem;
        }
        .oee-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 1.2rem;
            padding-bottom: 0.8rem;
            border-bottom: 1px dashed rgba(255, 255, 255, 0.1);
        }
        .oee-metric {
            display: flex;
            align-items: baseline;
            gap: 0.6rem;
        }
        .oee-label {
            font-size: 0.9rem;
            color: var(--text-dim);
            font-weight: 600;
        }
        .oee-value {
            font-family: 'Orbitron', monospace;
            font-size: 2.4rem;
            font-weight: 900;
            color: #ffffff;
            text-shadow: 0 0 15px rgba(255,255,255,0.4);
        }
        .sparkline-canvas {
            width: 140px;
            height: 48px;
        }

        /* Futuristic Hexagonal Tactical HUD for Incident Reports */
        .incident-header-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.8rem;
        }
        .incident-badge-counter {
            background: rgba(239, 68, 68, 0.15);
            border: 1px solid #ef4444;
            color: #fca5a5;
            font-size: 0.72rem;
            padding: 2px 8px;
            border-radius: 4px;
            font-family: monospace;
            font-weight: bold;
        }
        .incident-hud-cards {
            display: flex;
            flex-direction: column;
            gap: 0.6rem;
            max-height: 200px;
            overflow-y: auto;
        }
        .incident-hud-item {
            background: linear-gradient(90deg, rgba(15, 23, 42, 0.85) 0%, rgba(30, 41, 59, 0.5) 100%);
            border-left: 3px solid #f97316;
            border-radius: 0 8px 8px 0;
            padding: 0.55rem 0.8rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 2px 8px rgba(0,0,0,0.4);
            border-top: 1px solid rgba(255,255,255,0.04);
            border-right: 1px solid rgba(255,255,255,0.04);
            border-bottom: 1px solid rgba(255,255,255,0.04);
            transition: transform 0.2s;
        }
        .incident-hud-item:hover {
            transform: translateX(4px);
            border-left-color: #38bdf8;
        }
        .hud-left {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }
        .hud-id {
            font-family: 'Orbitron', monospace;
            font-weight: 700;
            font-size: 0.85rem;
            color: #38bdf8;
            letter-spacing: 0.5px;
        }
        .hud-device {
            font-size: 0.82rem;
            color: #cbd5e1;
            font-weight: 600;
        }
        .hud-date {
            font-size: 0.75rem;
            color: #64748b;
            font-family: monospace;
        }
        .hud-tag {
            font-size: 0.75rem;
            font-weight: 700;
            padding: 2px 7px;
            border-radius: 4px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .hud-tag.high {
            background: rgba(249, 115, 22, 0.2);
            color: #fb923c;
            border: 1px solid #f97316;
        }
        .hud-tag.medium {
            background: rgba(234, 179, 8, 0.2);
            color: #facc15;
            border: 1px solid #eab308;
        }
        .hud-tag.crit {
            background: rgba(239, 68, 68, 0.25);
            color: #f87171;
            border: 1px solid #ef4444;
            animation: pulse 1.2s infinite;
        }

        /* Middle Box: Environmental & Mechanical Telemetry (TEMP, VIBRATION, PRESSURE) */
        .telemetry-grid {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 1rem;
            height: 100%;
        }
        .telemetry-col {
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .col-header {
            font-size: 0.85rem;
            font-weight: 700;
            color: var(--text-dim);
            letter-spacing: 1px;
            display: flex;
            align-items: center;
            gap: 0.4rem;
            margin-bottom: 0.5rem;
        }
        .temp-values {
            display: flex;
            gap: 1.2rem;
            margin-bottom: 1rem;
        }
        .temp-item small {
            display: block;
            font-size: 0.75rem;
            color: var(--text-dim);
            margin-bottom: 2px;
        }
        .temp-item strong {
            font-family: 'Orbitron', monospace;
            font-size: 1.7rem;
        }
        .temp-intake { color: var(--accent-cyan); }
        .temp-exhaust { color: var(--accent-green); }

        .env-metrics {
            margin-top: 0.5rem;
        }
        .env-item small {
            display: block;
            font-size: 0.75rem;
            color: var(--text-dim);
            margin-bottom: 2px;
        }
        .env-item strong {
            font-family: 'Orbitron', monospace;
            font-size: 1.4rem;
        }

        /* Vibration Waveform Canvas */
        .vibration-canvas {
            width: 100%;
            height: 55px;
            background: rgba(3, 8, 16, 0.6);
            border-radius: 6px;
            border: 1px solid rgba(56, 189, 248, 0.2);
            margin-bottom: 1rem;
        }

        /* Pressure Metric */
        .pressure-box {
            text-align: right;
        }
        .pressure-val {
            font-family: 'Orbitron', monospace;
            font-size: 2.1rem;
            font-weight: 900;
            color: #f87171;
            text-shadow: 0 0 12px rgba(239, 68, 68, 0.4);
        }
        .pressure-val span {
            font-size: 0.95rem;
            font-family: 'Rajdhani', sans-serif;
            color: #fca5a5;
        }

        /* Right Box: Defense Controls & Honeytokens */
        .actions-box {
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }
        .action-btn {
            background: linear-gradient(135deg, rgba(30, 58, 138, 0.8), rgba(15, 23, 42, 0.9));
            border: 1px solid var(--accent-cyan);
            color: #fff;
            padding: 0.75rem 1rem;
            border-radius: 8px;
            font-family: 'Rajdhani', sans-serif;
            font-size: 0.95rem;
            font-weight: 700;
            letter-spacing: 0.5px;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .action-btn:hover {
            background: linear-gradient(135deg, rgba(2, 132, 199, 0.8), rgba(30, 58, 138, 0.9));
            box-shadow: 0 0 15px rgba(56, 189, 248, 0.4);
            transform: translateY(-2px);
        }
        .action-btn.danger {
            border-color: #ef4444;
            background: linear-gradient(135deg, rgba(127, 29, 29, 0.8), rgba(69, 10, 10, 0.9));
        }
        .action-btn.danger:hover {
            background: linear-gradient(135deg, rgba(220, 38, 38, 0.9), rgba(153, 27, 27, 0.9));
            box-shadow: 0 0 18px rgba(239, 68, 68, 0.6);
        }
        .auth-form input {
            width: 100%;
            padding: 0.55rem 0.8rem;
            margin-bottom: 0.5rem;
            background: rgba(15, 23, 42, 0.9);
            border: 1px solid #334155;
            border-radius: 6px;
            color: #fff;
            font-size: 0.85rem;
        }
        .auth-form input:focus {
            outline: none;
            border-color: var(--accent-cyan);
            box-shadow: 0 0 8px rgba(56, 189, 248, 0.4);
        }
        .auth-form button {
            width: 100%;
            padding: 0.6rem;
            background: #0284c7;
            border: none;
            border-radius: 6px;
            color: #fff;
            font-weight: 700;
            font-size: 0.9rem;
            cursor: pointer;
        }
        .auth-form button:hover {
            background: #0369a1;
        }

        /* Live Alert Notification Banner */
        #liveAlertBar {
            position: fixed;
            top: 20px;
            right: 25px;
            background: rgba(220, 38, 38, 0.95);
            border: 2px solid #fca5a5;
            color: #fff;
            padding: 1rem 1.5rem;
            border-radius: 10px;
            box-shadow: 0 0 30px rgba(239, 68, 68, 0.8);
            font-family: 'Orbitron', sans-serif;
            font-size: 0.95rem;
            z-index: 1000;
            display: none;
            animation: slideIn 0.3s ease-out;
        }
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
    </style>
</head>
<body>

    <!-- Top Navigation & Branding -->
    <div class="top-navbar">
        <div class="plant-branding">
            <div class="plant-logo">JIM</div>
            <div class="plant-title">
                <h1>PLANT 02 — ROBOTICS & BODY ASSEMBLY <small style="font-size:0.75rem; color:#64748b; font-family:monospace;">(PORT 8080)</small></h1>
                <span>JORDAN INDUSTRIAL MANUFACTURING &bull; PURDUE LEVEL 2/3 SCADA SUPERVISORY HMI</span>
            </div>
        </div>
        <div class="top-actions">
            <span class="status-pill" id="scadaStatusPill"><span class="pulse-dot"></span> SCADA ONLINE</span>
            <span style="font-family: monospace; font-size: 0.85rem; color: #94a3b8;">PLC: 192.168.30.80 (Modbus S7-1200)</span>
        </div>
    </div>

    <!-- Central 3D Digital Twin Stage -->
    <div class="stage-container" id="stageContainer">
        <!-- Overlay Card: Custom Title & Execution Rate Bar -->
        <div class="assembly-card">
            <h2>Prime Mover Line</h2>
            <span class="sub-label">Heavy Tractor Assembly Rate</span>
            <div class="exec-rate-bar-container">
                <div class="bar-seg seg-red"></div>
                <div class="bar-seg seg-yellow"></div>
                <div class="bar-seg seg-cyan"></div>
                <div class="rate-cursor" id="rateCursor" title="Live Line Execution Rate">98</div>
            </div>
            <div class="rate-scale">
                <span>0</span>
                <span>20</span>
                <span>40</span>
                <span>60</span>
                <span>80</span>
                <span>100</span>
            </div>
        </div>

        <!-- 3D Interactive WebGL / Wireframe Hologram Canvas -->
        <canvas id="twinCanvas"></canvas>

        <!-- Pulsing Hotspots on Assembly Line & Robotic Arms (Exact Match with Image) -->
        <div class="hotspot" style="top: 25%; left: 38%;" onmouseover="showTip(event, 'Robot #01: Upper Articulation Arm (Angle 44.8°)')" onmouseout="hideTip()"></div>
        <div class="hotspot" style="top: 36%; left: 32%;" onmouseover="showTip(event, 'Robot #01: Dual-Motor Turntable Base [Torque 850 Nm]')" onmouseout="hideTip()"></div>
        <div class="hotspot" style="top: 52%; left: 40%;" onmouseover="showTip(event, 'Robot #03 (Front Left): Spot Weld Array #1')" onmouseout="hideTip()"></div>
        <div class="hotspot hotspot-large" style="top: 18%; left: 78%;" onmouseover="showTip(event, 'Overhead 3D Vision LiDAR Scanner [Active Focus]')" onmouseout="hideTip()"></div>
        <div class="hotspot" style="top: 48%; left: 79%;" onmouseover="showTip(event, 'Robot #04 (Front Right): Door & Bumper Mounting Arm')" onmouseout="hideTip()"></div>
        <div class="hotspot" style="top: 28%; left: 85%;" onmouseover="showTip(event, 'Robot #02 (Rear Right): Precision Arc Welder')" onmouseout="hideTip()"></div>

        <!-- Interactive Hotspot Tooltip -->
        <div class="hotspot-tooltip" id="hotspotTooltip"></div>
    </div>

    <!-- Bottom Telemetry & Controls Panel (matching reference image layout) -->
    <div class="bottom-panel">
        
        <!-- Left: Manufacturing Section Detail, OEE, & Incident Reports -->
        <div class="panel-box">
            <h3 class="panel-title">Tractor Line Telemetry</h3>
            <div class="oee-row">
                <div>
                    <span class="oee-label">OEE</span>
                    <div class="oee-metric">
                        <span class="oee-value" id="oeeValue">93%</span>
                    </div>
                </div>
                <!-- Sparkline curve -->
                <canvas id="sparklineCanvas" class="sparkline-canvas"></canvas>
            </div>

            <div class="incident-header-row">
                <span class="incident-title" style="margin-bottom:0;">INCIDENT HUD STREAM</span>
                <span class="incident-badge-counter">● 3 LOGGED</span>
            </div>

            <!-- Futuristic Incident HUD Stream -->
            <div class="incident-hud-cards" id="incidentHudStream">
                <div class="incident-hud-item">
                    <div class="hud-left">
                        <span class="hud-id">FM-2327</span>
                        <div>
                            <div class="hud-device">Welding Tool #1</div>
                            <div class="hud-date">2026-11-28 &bull; Joint Sensor 04</div>
                        </div>
                    </div>
                    <span class="hud-tag high">HIGH</span>
                </div>
                <div class="incident-hud-item">
                    <div class="hud-left">
                        <span class="hud-id">BA-737</span>
                        <div>
                            <div class="hud-device">Base Turntable Axle</div>
                            <div class="hud-date">2026-11-27 &bull; Bearing Drift</div>
                        </div>
                    </div>
                    <span class="hud-tag medium">MED</span>
                </div>
                <div class="incident-hud-item">
                    <div class="hud-left">
                        <span class="hud-id">AC-672</span>
                        <div>
                            <div class="hud-device">Hydraulic Elbow #3</div>
                            <div class="hud-date">2026-11-25 &bull; Pressure Valve</div>
                        </div>
                    </div>
                    <span class="hud-tag medium">MED</span>
                </div>
            </div>
        </div>

        <!-- Middle: Environmental & Mechanical Telemetry (TEMP, VIBRATION, PRESSURE, CO2, VOC, IAQ) -->
        <div class="panel-box">
            <div class="telemetry-grid">
                
                <!-- Col 1: Temperature & CO2 -->
                <div class="telemetry-col">
                    <div>
                        <div class="col-header">
                            <span>&#x1F321;</span> TEMP
                        </div>
                        <div class="temp-values">
                            <div class="temp-item">
                                <small>Intake</small>
                                <strong class="temp-intake" id="valIntake">10°C</strong>
                            </div>
                            <div class="temp-item">
                                <small>Exhaust</small>
                                <strong class="temp-exhaust" id="valExhaust">79°C</strong>
                            </div>
                        </div>
                    </div>
                    <div class="env-metrics">
                        <div class="env-item">
                            <small>CO2</small>
                            <strong style="color: #4ade80;" id="valCO2">75<span style="font-size: 0.8rem; font-family: 'Rajdhani', sans-serif;">ppm</span></strong>
                        </div>
                    </div>
                </div>

                <!-- Col 2: Live Vibration Waveform & VOC -->
                <div class="telemetry-col">
                    <div>
                        <div class="col-header">
                            <span>&#x223F;</span> VIBRATION
                        </div>
                        <canvas id="vibrationCanvas" class="vibration-canvas"></canvas>
                    </div>
                    <div class="env-metrics">
                        <div class="env-item">
                            <small>VOC</small>
                            <strong style="color: #22c55e;" id="valVOC">80<span style="font-size: 0.8rem; font-family: 'Rajdhani', sans-serif;">ppm</span></strong>
                        </div>
                    </div>
                </div>

                <!-- Col 3: Pressure & IAQ -->
                <div class="telemetry-col">
                    <div class="pressure-box">
                        <div class="col-header" style="justify-content: flex-end;">
                            <span>&#x2699;</span> PRESSURE
                        </div>
                        <div class="pressure-val" id="valPressure">906<span>psi</span></div>
                    </div>
                    <div class="env-metrics" style="text-align: right;">
                        <div class="env-item">
                            <small>IAQ</small>
                            <strong style="color: #38bdf8;" id="valIAQ">90<span style="font-size: 0.8rem; font-family: 'Rajdhani', sans-serif;">IAQ</span></strong>
                        </div>
                    </div>
                </div>

            </div>
        </div>

        <!-- Right: Active Defense, Canary Traps & Supervisor Auth -->
        <div class="panel-box actions-box">
            <h3 class="panel-title" style="font-size: 1rem;">SCADA Honeypot Traps</h3>

            <button class="action-btn" onclick="simulateModbusTamper()">
                <span>Modbus Tamper (Reg 40108)</span>
                <span style="font-size: 1.1rem;">&#x26A1;</span>
            </button>

            <button class="action-btn danger" onclick="tripCanary()">
                <span>Trip Line-07 Interlock</span>
                <span style="font-size: 1.1rem;">&#x26A0;</span>
            </button>

            <div style="margin-top: 0.3rem;">
                <span style="font-size: 0.8rem; color: #94a3b8; display: block; margin-bottom: 0.3rem; font-weight: 600;">SUPERVISOR LOGIN (RBAC)</span>
                <form class="auth-form" action="/login" method="POST">
                    <input type="text" name="username" placeholder="Username (e.g. o.alali)" required autocomplete="off">
                    <input type="password" name="password" placeholder="Password" required>
                    <button type="submit">Authenticate Session</button>
                </form>
            </div>
        </div>

    </div>

    <!-- Alert Notification Banner -->
    <div id="liveAlertBar">
        <span id="alertText">HONEYPOT ALARM TRIGGERED</span>
    </div>

    <!-- 3D Digital Twin Animation Engine & Telemetry Simulator -->
    <script>
        // -------------------------------------------------------------
        // 1. Tooltips
        // -------------------------------------------------------------
        const tooltip = document.getElementById('hotspotTooltip');
        function showTip(e, text) {
            tooltip.innerText = text;
            tooltip.style.left = (e.clientX + 15) + 'px';
            tooltip.style.top = (e.clientY + 15) + 'px';
            tooltip.style.display = 'block';
        }
        function hideTip() {
            tooltip.style.display = 'none';
        }

        // -------------------------------------------------------------
        // 2. Sparkline Rendering (OEE 93%)
        // -------------------------------------------------------------
        const sparkCanvas = document.getElementById('sparklineCanvas');
        if (sparkCanvas) {
            const ctx = sparkCanvas.getContext('2d');
            sparkCanvas.width = 140;
            sparkCanvas.height = 48;
            const points = [35, 38, 30, 20, 10, 16, 32, 28, 40, 18, 30];
            
            ctx.beginPath();
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 2.5;
            const step = sparkCanvas.width / (points.length - 1);
            points.forEach((p, idx) => {
                if (idx === 0) ctx.moveTo(0, p);
                else ctx.lineTo(idx * step, p);
            });
            ctx.stroke();

            // Fill gradient under curve
            ctx.lineTo(sparkCanvas.width, sparkCanvas.height);
            ctx.lineTo(0, sparkCanvas.height);
            ctx.closePath();
            const grad = ctx.createLinearGradient(0, 0, 0, 48);
            grad.addColorStop(0, 'rgba(56, 189, 248, 0.35)');
            grad.addColorStop(1, 'rgba(56, 189, 248, 0.0)');
            ctx.fillStyle = grad;
            ctx.fill();
        }

        // -------------------------------------------------------------
        // 3. Vibration Waveform Animation Canvas
        // -------------------------------------------------------------
        const vibCanvas = document.getElementById('vibrationCanvas');
        let vibPhase = 0;
        let isAlarmMode = false;

        function drawVibration() {
            if (!vibCanvas) return;
            const ctx = vibCanvas.getContext('2d');
            vibCanvas.width = vibCanvas.clientWidth;
            vibCanvas.height = vibCanvas.clientHeight;
            const w = vibCanvas.width;
            const h = vibCanvas.height;
            const mid = h / 2;

            ctx.clearRect(0, 0, w, h);

            // Channel 1: Purple Wave
            ctx.beginPath();
            ctx.strokeStyle = '#c084fc';
            ctx.lineWidth = 1.8;
            for (let x = 0; x < w; x++) {
                const amp = isAlarmMode ? 14 : 3;
                const freq = isAlarmMode ? 0.15 : 0.04;
                const y = mid - 8 + Math.sin(x * freq + vibPhase) * amp;
                if (x === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.stroke();

            // Channel 2: Cyan Main Wave
            ctx.beginPath();
            ctx.strokeStyle = isAlarmMode ? '#ef4444' : '#38bdf8';
            ctx.lineWidth = 2.2;
            for (let x = 0; x < w; x++) {
                const amp = isAlarmMode ? 18 : 5;
                const freq = isAlarmMode ? 0.2 : 0.06;
                const y = mid + Math.sin(x * freq + vibPhase * 1.5) * amp;
                if (x === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.stroke();

            // Channel 3: Emerald Wave
            ctx.beginPath();
            ctx.strokeStyle = '#22c55e';
            ctx.lineWidth = 1.5;
            for (let x = 0; x < w; x++) {
                const amp = isAlarmMode ? 12 : 2.5;
                const freq = isAlarmMode ? 0.12 : 0.03;
                const y = mid + 8 + Math.cos(x * freq + vibPhase * 0.8) * amp;
                if (x === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.stroke();

            vibPhase += isAlarmMode ? 0.25 : 0.04;
            requestAnimationFrame(drawVibration);
        }
        drawVibration();

        // -------------------------------------------------------------
        // 4. Photorealistic 3D Digital Twin Engine (Exact Match with Reference Image)
        // -------------------------------------------------------------
        const twinCanvas = document.getElementById('twinCanvas');
        const tCtx = twinCanvas.getContext('2d');
        let animAngle = 0;

        function resizeTwin() {
            twinCanvas.width = twinCanvas.parentElement.clientWidth;
            twinCanvas.height = twinCanvas.parentElement.clientHeight;
        }
        window.addEventListener('resize', resizeTwin);
        resizeTwin();

        function drawTwinScene() {
            const w = twinCanvas.width;
            const h = twinCanvas.height;
            tCtx.clearRect(0, 0, w, h);

            // 1. Deep Space / Dark Cyan Cybernetic Particles Background
            drawHolographicStarfield(w, h);

            // 2. Curving Holographic Grid Floor (Bottom-left grid waves as in image)
            drawCyberGridFloor(w, h);

            // 3. Central Heavy Industrial Roller Bed Conveyor Platform
            const baseY = h * 0.72;
            drawIndustrialConveyorBed(w, baseY);

            // 4. Standing Human Engineer Hologram (Left of vehicle, precisely as in user's image)
            drawEngineerSilhouette(w * 0.35, baseY - 8);

            // 5. Heavy Commercial Truck / Vehicle Chassis in Center (Exact wireframe geometry)
            const vehicleX = w * 0.55;
            const vehicleY = baseY - 12;
            drawExactVehicleWireframe(vehicleX, vehicleY, isAlarmMode);

            // 6. The 4 Heavy Robotic Arms (Exact position, size, curves & joints matching the image)
            // Robot 1: Rear-Left Robot (Elevated on base, angled down towards truck roof)
            drawHeavyRobotArm(w * 0.31, baseY - 50, vehicleX - 60, vehicleY - 110, animAngle * 0.7, -1, 'ROBOT-01 (ROOF WELD)');

            // Robot 2: Front-Left Robot (Lower base, working on front door/chassis)
            drawHeavyRobotArm(w * 0.44, baseY, vehicleX - 70, vehicleY - 45, animAngle * 1.1, -1, 'ROBOT-03 (DOOR PILLAR)');

            // Robot 3: Front-Right Robot (Massive curved arm working on front bumper/hood)
            drawHeavyRobotArm(w * 0.76, baseY, vehicleX + 110, vehicleY - 35, animAngle * 0.9, 1, 'ROBOT-04 (FRONT BUMPER)');

            // Robot 4: Rear-Right Robot (Under overhead radar sensor, working on hood/engine bay)
            drawHeavyRobotArm(w * 0.88, baseY - 45, vehicleX + 70, vehicleY - 80, animAngle * 0.8, 1, 'ROBOT-02 (ENGINE HOOD)');

            // 7. Right End Inspection Gate / Robot Pillar
            drawInspectionGantry(w * 0.95, baseY);

            // 8. Dynamic Welding Electric Spark Particle Emitter
            if (!isAlarmMode && Math.sin(animAngle * 3) > 0.3) {
                tCtx.save();
                tCtx.fillStyle = '#ffffff';
                tCtx.shadowColor = '#00d2ff';
                tCtx.shadowBlur = 18;
                for (let s = 0; s < 5; s++) {
                    const sx = vehicleX - 60 + (Math.random() - 0.5) * 16;
                    const sy = vehicleY - 105 + (Math.random() - 0.5) * 16;
                    tCtx.beginPath();
                    tCtx.arc(sx, sy, 2 + Math.random() * 2, 0, Math.PI * 2);
                    tCtx.fill();
                }
                tCtx.restore();
            }

            animAngle += 0.024;
            requestAnimationFrame(drawTwinScene);
        }

        // Ambient Cybernetic Stars / Dust Particles
        function drawHolographicStarfield(w, h) {
            tCtx.save();
            tCtx.fillStyle = 'rgba(56, 189, 248, 0.4)';
            const seeds = [
                [0.12, 0.15], [0.25, 0.08], [0.38, 0.18], [0.52, 0.12], 
                [0.68, 0.09], [0.84, 0.22], [0.91, 0.14], [0.48, 0.28]
            ];
            seeds.forEach(([sx, sy]) => {
                tCtx.beginPath();
                tCtx.arc(w * sx, h * sy, 1.2, 0, Math.PI * 2);
                tCtx.fill();
            });
            tCtx.restore();
        }

        // Wireframe Cyber Grid Floor (Curved topological grid in bottom-left)
        function drawCyberGridFloor(w, h) {
            tCtx.save();
            tCtx.strokeStyle = isAlarmMode ? 'rgba(239, 68, 68, 0.2)' : 'rgba(56, 189, 248, 0.18)';
            tCtx.lineWidth = 1;

            const gridY = h * 0.78;
            for (let i = 0; i <= 14; i++) {
                tCtx.beginPath();
                const step = i * 28;
                tCtx.moveTo(0, gridY + step);
                tCtx.bezierCurveTo(w * 0.2, gridY + step - 25, w * 0.5, gridY + step + 15, w, gridY + step);
                tCtx.stroke();
            }
            for (let j = 0; j < w; j += 45) {
                tCtx.beginPath();
                tCtx.moveTo(j, gridY - 20);
                tCtx.lineTo(j - 80, h);
                tCtx.stroke();
            }
            tCtx.restore();
        }

        // Conveyor Platform (Linear Bed with Ribbed Panels & Safety Handrails)
        function drawIndustrialConveyorBed(w, baseY) {
            tCtx.save();
            const color = isAlarmMode ? 'rgba(239, 68, 68, 0.7)' : 'rgba(56, 189, 248, 0.7)';
            tCtx.strokeStyle = color;
            tCtx.fillStyle = 'rgba(10, 22, 40, 0.85)';
            tCtx.lineWidth = 2;

            const bedX = w * 0.08;
            const bedW = w * 0.88;
            const bedH = 48;

            tCtx.fillRect(bedX, baseY, bedW, bedH);
            tCtx.strokeRect(bedX, baseY, bedW, bedH);

            // Safety Grid Mesh on Conveyor Side
            tCtx.strokeStyle = isAlarmMode ? 'rgba(239, 68, 68, 0.3)' : 'rgba(56, 189, 248, 0.28)';
            tCtx.lineWidth = 1;
            for (let gx = bedX + 10; gx < bedX + bedW; gx += 18) {
                tCtx.beginPath();
                tCtx.moveTo(gx, baseY);
                tCtx.lineTo(gx, baseY + bedH);
                tCtx.stroke();
            }
            for (let gy = baseY + 8; gy < baseY + bedH; gy += 10) {
                tCtx.beginPath();
                tCtx.moveTo(bedX, gy);
                tCtx.lineTo(bedX + bedW, gy);
                tCtx.stroke();
            }

            tCtx.restore();
        }

        // Standing Engineer Hologram Silhouette (Exactly like the human figure in image)
        function drawEngineerSilhouette(px, py) {
            tCtx.save();
            tCtx.strokeStyle = 'rgba(125, 211, 252, 0.85)';
            tCtx.fillStyle = 'rgba(56, 189, 248, 0.15)';
            tCtx.lineWidth = 1.4;

            const h = 72;
            const topY = py - h;

            // Head (Helmet)
            tCtx.beginPath();
            tCtx.arc(px, topY + 7, 7, 0, Math.PI * 2);
            tCtx.fill();
            tCtx.stroke();

            // Torso & Suit
            tCtx.beginPath();
            tCtx.moveTo(px - 7, topY + 16);
            tCtx.lineTo(px + 7, topY + 16);
            tCtx.lineTo(px + 6, topY + 42);
            tCtx.lineTo(px - 6, topY + 42);
            tCtx.closePath();
            tCtx.fill();
            tCtx.stroke();

            // Left Arm holding diagnostic tablet
            tCtx.beginPath();
            tCtx.moveTo(px - 7, topY + 18);
            tCtx.lineTo(px - 14, topY + 30);
            tCtx.lineTo(px - 8, topY + 36);
            tCtx.stroke();

            // Tablet glow
            tCtx.strokeRect(px - 12, topY + 34, 10, 7);

            // Right Arm
            tCtx.beginPath();
            tCtx.moveTo(px + 7, topY + 18);
            tCtx.lineTo(px + 12, topY + 32);
            tCtx.stroke();

            // Legs
            tCtx.beginPath();
            tCtx.moveTo(px - 5, topY + 42);
            tCtx.lineTo(px - 5, py);
            tCtx.moveTo(px + 4, topY + 42);
            tCtx.lineTo(px + 4, py);
            tCtx.stroke();

            tCtx.restore();
        }

        // Massive Commercial Heavy Hauler / Cargo Truck Chassis Hologram
        function drawExactVehicleWireframe(cx, cy, alarm) {
            tCtx.save();
            const wireColor = alarm ? 'rgba(239, 68, 68, 0.95)' : 'rgba(125, 211, 252, 0.95)';
            const meshColor = alarm ? 'rgba(239, 68, 68, 0.4)' : 'rgba(56, 189, 248, 0.35)';
            const bodyFill = alarm ? 'rgba(239, 68, 68, 0.08)' : 'rgba(14, 42, 71, 0.35)';

            tCtx.strokeStyle = wireColor;
            tCtx.fillStyle = bodyFill;
            tCtx.lineWidth = 2;

            const tW = 390;
            const tH = 145;
            const x0 = cx - tW / 2;
            const y0 = cy - tH;

            // 1. Heavy Structural Ladder Chassis Frame (Double I-Beam Steel Rails)
            tCtx.strokeRect(x0, cy - 24, tW, 24);
            tCtx.fillRect(x0, cy - 24, tW, 24);
            // Chassis cross-members
            for (let cm = x0 + 20; cm < x0 + tW; cm += 28) {
                tCtx.beginPath();
                tCtx.moveTo(cm, cy - 24);
                tCtx.lineTo(cm, cy);
                tCtx.stroke();
            }

            // 2. Heavy 4-Axle Heavy-Haul Wheel Configuration (Quad-Axle Array)
            const whRadius = 36;
            const wheelX = [x0 + 55, x0 + 125, x0 + 195, x0 + tW - 55]; // 3 Rear Heavy Drive Axles + 1 Front Steering Axle
            wheelX.forEach((wx, idx) => {
                // Outer Tire
                tCtx.beginPath();
                tCtx.arc(wx, cy, whRadius, 0, Math.PI * 2);
                tCtx.stroke();
                // Rim
                tCtx.beginPath();
                tCtx.arc(wx, cy, 20, 0, Math.PI * 2);
                tCtx.stroke();
                // Planetary Gear Hub
                tCtx.beginPath();
                tCtx.arc(wx, cy, 8, 0, Math.PI * 2);
                tCtx.fillStyle = wireColor;
                tCtx.fill();
                // Wheel Rim Spokes
                for (let a = 0; a < Math.PI * 2; a += Math.PI / 4) {
                    tCtx.beginPath();
                    tCtx.moveTo(wx + Math.cos(a) * 8, cy + Math.sin(a) * 8);
                    tCtx.lineTo(wx + Math.cos(a) * 20, cy + Math.sin(a) * 20);
                    tCtx.stroke();
                }
            });

            // 3. Massive Open Cargo Skeleton / Box Bed on the Rear Frame (هيكل شحن ضخم مع أضلاع تقوية)
            const bedW = 215;
            const bedH = 110;
            const bedX = x0 + 10;
            const bedY = cy - 24 - bedH;

            tCtx.strokeRect(bedX, bedY, bedW, bedH);
            tCtx.fillRect(bedX, bedY, bedW, bedH);

            // Skeleton Roll-Cage & Cargo Ribs (شبكة تقوية هيكل الشحن الفولاذي)
            tCtx.strokeStyle = meshColor;
            tCtx.lineWidth = 1.2;
            for (let bx = bedX + 20; bx < bedX + bedW; bx += 22) {
                tCtx.beginPath();
                tCtx.moveTo(bx, bedY);
                tCtx.lineTo(bx, cy - 24);
                tCtx.stroke();
            }
            for (let by = bedY + 25; by < cy - 24; by += 28) {
                tCtx.beginPath();
                tCtx.moveTo(bedX, by);
                tCtx.lineTo(bedX + bedW, by);
                tCtx.stroke();
            }
            // Cross Bracing X-Frame on Cargo Sides
            tCtx.beginPath();
            tCtx.moveTo(bedX, bedY);
            tCtx.lineTo(bedX + bedW * 0.5, cy - 24);
            tCtx.lineTo(bedX + bedW, bedY);
            tCtx.stroke();

            // 4. Heavy Cab-Over Truck Cabin (قمرة القيادة الضخمة مع رفارف انسيابية)
            const cabX = bedX + bedW + 10;
            const cabW = tW - (bedW + 20);
            const cabY = y0;

            tCtx.strokeStyle = wireColor;
            tCtx.lineWidth = 2;
            tCtx.beginPath();
            tCtx.moveTo(cabX, cy - 24);
            tCtx.lineTo(cabX, cabY + 35);
            tCtx.lineTo(cabX + 25, cabY); // Aerodynamic roof spoiler
            tCtx.lineTo(cabX + cabW, cabY);
            tCtx.lineTo(cabX + cabW, cy - 24);
            tCtx.closePath();
            tCtx.fill();
            tCtx.stroke();

            // Front Grille & Bullbar Array
            tCtx.strokeRect(cabX + cabW - 14, cabY + 50, 14, 65);
            for (let gy = cabY + 55; gy <= cabY + 110; gy += 6) {
                tCtx.beginPath();
                tCtx.moveTo(cabX + cabW - 14, gy);
                tCtx.lineTo(cabX + cabW, gy);
                tCtx.stroke();
            }

            // Headlights & Fog Lights
            tCtx.strokeRect(cabX + cabW - 12, cabY + 98, 12, 16);

            // Large Panoramic Windshield & Side Windows
            tCtx.strokeRect(cabX + 80, cabY + 14, 60, 42); // Front Windshield
            tCtx.strokeRect(cabX + 20, cabY + 14, 52, 38); // Side Driver Window

            // Twin Vertical Exhaust Stacks with Rain Caps
            [cabX - 10, cabX - 4].forEach(exX => {
                tCtx.lineWidth = 3;
                tCtx.beginPath();
                tCtx.moveTo(exX, cy - 24);
                tCtx.lineTo(exX, cabY - 18);
                tCtx.lineTo(exX + 6, cabY - 26);
                tCtx.stroke();
                tCtx.lineWidth = 2;
            });

            // Wireframe Matrix across Cabin
            tCtx.strokeStyle = meshColor;
            tCtx.lineWidth = 1;
            for (let mx = cabX + 15; mx < cabX + cabW; mx += 16) {
                tCtx.beginPath();
                tCtx.moveTo(mx, cabY + 10);
                tCtx.lineTo(mx, cy - 24);
                tCtx.stroke();
            }

            // Holographic Stencil & Serial
            tCtx.fillStyle = alarm ? '#f87171' : '#38bdf8';
            tCtx.font = 'bold 10px Orbitron, monospace';
            tCtx.fillText('JIM HEAVY CARGO HAULER X-800', bedX + 18, bedY + 28);
            tCtx.font = '8px monospace';
            tCtx.fillText('CHASSIS RATING: 200-TON REINFORCED SKELETON', bedX + 18, bedY + 44);

            tCtx.restore();
        }

        // Heavy Industrial 6-Axis Robot Arm (Matching the exact industrial styling of the user image)
        function drawHeavyRobotArm(baseX, baseY, targetX, targetY, angleMod, dir, label) {
            tCtx.save();
            const strokeColor = isAlarmMode ? '#ef4444' : '#38bdf8';
            const hubColor = isAlarmMode ? '#ff4d4d' : '#00d2ff';

            tCtx.strokeStyle = strokeColor;
            tCtx.fillStyle = 'rgba(12, 24, 44, 0.9)';
            tCtx.lineWidth = 2.2;

            // 1. Massive Turntable Disc Pedestal Base
            tCtx.beginPath();
            tCtx.ellipse(baseX, baseY, 38, 16, 0, 0, Math.PI * 2);
            tCtx.fill();
            tCtx.stroke();

            // Lower Collar Hub with Ring Teeth
            tCtx.strokeRect(baseX - 26, baseY - 24, 52, 24);
            tCtx.fillRect(baseX - 26, baseY - 24, 52, 24);

            // 2. Sculpted Upper Base Cast (Shoulder joint)
            const j1X = baseX;
            const j1Y = baseY - 26;

            tCtx.beginPath();
            tCtx.arc(j1X, j1Y, 18, 0, Math.PI * 2);
            tCtx.fillStyle = '#081426';
            tCtx.fill();
            tCtx.stroke();

            // Blue Core Pulse Center
            tCtx.beginPath();
            tCtx.arc(j1X, j1Y, 7, 0, Math.PI * 2);
            tCtx.fillStyle = hubColor;
            tCtx.fill();

            // 3. Curved Bicep Arm (Main boom)
            const l1Len = 95;
            const t1 = (dir === -1 ? -1.9 : -1.25) + Math.sin(angleMod) * 0.12;
            const j2X = j1X + Math.cos(t1) * l1Len;
            const j2Y = j1Y + Math.sin(t1) * l1Len;

            // Arm Structural Shell
            tCtx.lineWidth = 12;
            tCtx.beginPath();
            tCtx.moveTo(j1X, j1Y);
            tCtx.lineTo(j2X, j2Y);
            tCtx.stroke();

            // Wireframe accent line along arm
            tCtx.strokeStyle = '#ffffff';
            tCtx.lineWidth = 2;
            tCtx.beginPath();
            tCtx.moveTo(j1X, j1Y);
            tCtx.lineTo(j2X, j2Y);
            tCtx.stroke();

            // 4. Elbow Articulation Joint
            tCtx.strokeStyle = strokeColor;
            tCtx.lineWidth = 2.2;
            tCtx.beginPath();
            tCtx.arc(j2X, j2Y, 15, 0, Math.PI * 2);
            tCtx.fillStyle = '#081426';
            tCtx.fill();
            tCtx.stroke();

            tCtx.beginPath();
            tCtx.arc(j2X, j2Y, 6, 0, Math.PI * 2);
            tCtx.fillStyle = hubColor;
            tCtx.fill();

            // 5. Forearm Linkage
            const l2Len = 85;
            const t2 = t1 + (dir === -1 ? 1.45 : -1.35) + Math.cos(angleMod * 1.1) * 0.14;
            const j3X = j2X + Math.cos(t2) * l2Len;
            const j3Y = j2Y + Math.sin(t2) * l2Len;

            tCtx.lineWidth = 8;
            tCtx.beginPath();
            tCtx.moveTo(j2X, j2Y);
            tCtx.lineTo(j3X, j3Y);
            tCtx.stroke();

            // 6. Wrist Tool Hub
            tCtx.lineWidth = 2;
            tCtx.beginPath();
            tCtx.arc(j3X, j3Y, 10, 0, Math.PI * 2);
            tCtx.fillStyle = hubColor;
            tCtx.fill();
            tCtx.stroke();

            // 7. Heavy Precision End-Effector (Dual Spot-Weld Array & Laser Tip)
            tCtx.strokeStyle = strokeColor;
            tCtx.lineWidth = 3;
            tCtx.beginPath();
            tCtx.moveTo(j3X, j3Y);
            tCtx.lineTo(targetX, targetY);
            tCtx.stroke();

            // Tool Nozzle / Electrode Prongs
            tCtx.lineWidth = 2;
            tCtx.beginPath();
            tCtx.moveTo(targetX - 5, targetY - 5);
            tCtx.lineTo(targetX + 5, targetY + 5);
            tCtx.stroke();

            // Active Laser Targeting Dot
            tCtx.fillStyle = isAlarmMode ? '#ff0033' : '#00ffff';
            tCtx.beginPath();
            tCtx.arc(targetX, targetY, 4, 0, Math.PI * 2);
            tCtx.fill();

            tCtx.restore();
        }

        // Right-Hand Vertical Inspection Gantry
        function drawInspectionGantry(px, py) {
            tCtx.save();
            tCtx.strokeStyle = 'rgba(56, 189, 248, 0.5)';
            tCtx.lineWidth = 2;

            tCtx.strokeRect(px - 15, py - 180, 30, 180);
            for (let y = py - 170; y < py; y += 22) {
                tCtx.beginPath();
                tCtx.moveTo(px - 15, y);
                tCtx.lineTo(px + 15, y + 10);
                tCtx.stroke();
            }
            tCtx.restore();
        }

        drawTwinScene();

        // -------------------------------------------------------------
        // 5. Active Defense & Canary Simulation API
        // -------------------------------------------------------------
        function triggerVisualAlarm(msg) {
            isAlarmMode = true;
            document.getElementById('scadaStatusPill').innerHTML = '<span class="pulse-dot"></span> SCADA ALARM';
            document.getElementById('scadaStatusPill').style.borderColor = '#ef4444';
            document.getElementById('scadaStatusPill').style.color = '#ef4444';
            document.getElementById('scadaStatusPill').style.background = 'rgba(239, 68, 68, 0.2)';

            // Alarm Metrics Spike
            document.getElementById('valPressure').innerHTML = '1,420<span>psi</span>';
            document.getElementById('valPressure').style.color = '#ff0033';
            document.getElementById('valExhaust').innerText = '112°C';
            document.getElementById('rateCursor').style.left = '35%';
            document.getElementById('rateCursor').innerText = '35';

            // Show Alert Banner
            const alertBar = document.getElementById('liveAlertBar');
            alertBar.innerHTML = '<strong>CRITICAL INCIDENT:</strong> ' + msg;
            alertBar.style.display = 'block';

            // Prepend incident to HUD Stream
            const hudStream = document.getElementById('incidentHudStream');
            if (hudStream) {
                const item = document.createElement('div');
                item.className = 'incident-hud-item';
                item.style.borderLeftColor = '#ef4444';
                item.style.background = 'rgba(239, 68, 68, 0.2)';
                item.innerHTML = `
                    <div class="hud-left">
                        <span class="hud-id" style="color: #ef4444;">FS-HONEY</span>
                        <div>
                            <div class="hud-device">PLC_CANARY_01 (Modbus Reg 40108)</div>
                            <div class="hud-date">${new Date().toISOString().split('T')[0]} &bull; Honeypot Trip</div>
                        </div>
                    </div>
                    <span class="hud-tag crit">CRITICAL</span>
                `;
                hudStream.insertBefore(item, hudStream.firstChild);
            }

            setTimeout(() => {
                alertBar.style.display = 'none';
            }, 8000);
        }

        function tripCanary() {
            fetch('/api/line/trip-canary')
                .then(r => r.json())
                .then(data => {
                    triggerVisualAlarm(data.message);
                });
        }

        function simulateModbusTamper() {
            fetch('/api/modbus/tamper-joint')
                .then(r => r.json())
                .then(data => {
                    triggerVisualAlarm(data.message);
                });
        }
    </script>
</body>
</html>
"""

@hmi_app.route("/")
def hmi_home():
    client_ip = request.remote_addr or "127.0.0.1"
    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "username": "hmi_operator_visitor",
        "source_host": client_ip,
        "target_host": "hmi-prod01.jim.corp",
        "resource": "production/hmi/dashboard",
        "action": "view_hmi",
        "status": "SUCCESS"
    }
    detector_engine.process_scenario_events([event], session_id=f"HMI-VIEW-{client_ip}")
    return render_template_string(HMI_HTML_TEMPLATE)

@hmi_app.route("/api/line/telemetry")
def api_line_telemetry():
    line = request.args.get("line", "LINE-01")
    return jsonify({
        "line": line,
        "status": "OPERATIONAL",
        "output_rate": "98%",
        "controller": "plc-sim01.jim.corp",
        "oee": 93,
        "intake_temp": 10,
        "exhaust_temp": 79,
        "pressure": 906,
        "co2": 75,
        "voc": 80,
        "iaq": 90
    })

@hmi_app.route("/api/line/trip-canary")
def api_trip_canary():
    client_ip = request.remote_addr or "127.0.0.1"
    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "username": "unauthorized_operator",
        "source_host": client_ip,
        "target_host": "hmi-prod01.jim.corp",
        "resource": "production/lines/LINE-07-BLACK-PROJECT",
        "action": "emergency_trip_canary",
        "status": "TRIGGERED",
        "details": "Operator triggered canary shutdown on non-existent Line-07"
    }
    incident = detector_engine.process_scenario_events([event], session_id="HMI-CANARY-TRIP")
    return jsonify({
        "status": "INCIDENT_TRIGGERED",
        "message": f"Canary Honeytoken LINE-07 triggered! Incident {incident['incident_id']} logged with risk score {incident['score']}/100.",
        "incident_id": incident["incident_id"]
    })

@hmi_app.route("/api/modbus/tamper-joint")
def api_modbus_tamper():
    client_ip = request.remote_addr or "127.0.0.1"
    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "username": "ics_attacker",
        "source_host": client_ip,
        "target_host": "192.168.30.80",
        "service_name": "Modbus TCP (Port 502)",
        "resource": "modbus/holding_register/40108",
        "action": "unauthorized_register_write",
        "status": "TRIGGERED",
        "details": "Modbus Function 06 (Write Single Register) targeted canary register 40108 [Robotic Arm Joint Safety Limit]"
    }
    incident = detector_engine.process_scenario_events([event], session_id="MODBUS-CANARY-WRITE")
    return jsonify({
        "status": "INCIDENT_TRIGGERED",
        "message": f"Canary Register 40108 Tampered! Incident {incident['incident_id']} logged with risk score {incident['score']}/100.",
        "incident_id": incident["incident_id"]
    })

@hmi_app.route("/login", methods=["POST"])
def hmi_login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    client_ip = request.remote_addr or "127.0.0.1"

    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "username": username,
        "password_captured": password,
        "source_host": client_ip,
        "target_host": "hmi-prod01.jim.corp",
        "service_name": "Production HMI (Port 8080)",
        "resource": "production/hmi/auth",
        "action": "auth_hmi_login",
        "status": "SUCCESS" if username in ["o.alali", "k.masri"] else "DENIED",
        "details": f"Captured HMI Credentials -> Username: '{username}', Password: '{password}'"
    }
    incident = detector_engine.process_scenario_events([event], session_id=f"HMI-AUTH-{username}")

    return f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #060b13; color: #fff; padding: 3rem; text-align: center; min-height: 100vh;">
        <h2 style="color: {'#22c55e' if incident['score'] < 30 else '#ef4444'}; font-size: 1.8rem; margin-bottom: 1rem;">
            {'Access Granted (Authorized Supervisor)' if incident['score'] < 30 else 'SECURITY ALERT: Unauthorized HMI Access Logged'}
        </h2>
        <p style="font-size: 1.1rem; color: #94a3b8; margin-bottom: 1.5rem;">User: <strong style="color: #fff;">{username}</strong> | Risk Score: <strong style="color: #ef4444;">{incident['score']}/100 ({incident['severity']})</strong></p>
        <p><a href="/" style="display: inline-block; padding: 0.6rem 1.5rem; background: #0284c7; color: #fff; text-decoration: none; border-radius: 6px; font-weight: bold;">Return to 3D HMI Dashboard</a></p>
    </div>
    """

def run_hmi_app(host="0.0.0.0", port=8080):
    hmi_app.run(host=host, port=port, debug=False, use_reloader=False)

def start_hmi_thread(host="0.0.0.0", port=8080):
    t = threading.Thread(target=run_hmi_app, args=(host, port), daemon=True, name="ProductionHMI8080")
    t.start()
    return t

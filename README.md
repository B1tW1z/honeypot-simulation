# Honeypot Simulator & Analyzer

This project contains a suite of tools designed to simulate honeypot activity, listen for real attacks, and visualize the data in real-time.

## Components

### 1. Attack Simulator (`sim.py`)
Simulates various network attacks (Port Scans, FTP/SSH Brute Force, HTTP requests) against a target IP.
- **Dry Run Mode**: Generate logs without network traffic.
- **Log Generation**: Creates realistic JSON logs.

### 2. Log Analyzer (`analyze.py`)
A CLI tool that parses JSON logs and produces a detailed threat intelligence report.
- **Features**: Top Attacking IPs, Port Analysis, Temporal Analysis, Sophistication Score.

### 3. Real Honeypot Listener (`server.py`)
A lightweight multi-threaded TCP server that listens on specified ports and logs incoming connection attempts and payloads.
- **Emulates**: Basic FTP, SSH, and HTTP services to trick scanners.
- **Logging**: Captures IP, Port, and Payload data to `honeypot_logs.json`.

### 4. Visual Dashboard (`dashboard.py`)
A real-time web dashboard built with Streamlit to monitor your honeypot.
- **Live Metrics**: Total attacks, unique IPs, top ports.
- **Charts**: Interactive graphs of attacks over time and by port.
- **Live Feed**: See attacks as they happen.

## Usage Guide

### Scenario A: Simulation & Analysis (Offline)
Generate fake data and analyze it.

1.  **Generate Logs**:
    ```bash
    python sim.py --output-log honeypot_logs.json --dry-run --intensity high --duration 10
    ```
2.  **Analyze**:
    ```bash
    python analyze.py honeypot_logs.json
    ```

### Scenario B: Real-Time Honeypot & Dashboard (Live)
Run a real listener and watch attacks come in (or simulate them against yourself).

1.  **Start the Dashboard** (requires `streamlit`, `pandas`, `plotly`):
    ```bash
    pip install streamlit pandas plotly
    streamlit run dashboard.py
    ```
    
2.  **Start the Listener**:
    ```bash
    python server.py --ports 8021 8022 8080
    ```

3.  **Attack Yourself (Simulate)**:
    Open a new terminal and fire attacks at your own listener:
    ```bash
    python sim.py --target 127.0.0.1 --duration 30
    ```

---

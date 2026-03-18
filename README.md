# RevAnalytics - Real-Time OBD-II RPM Monitor

A complete Python-based real-time OBD-II car diagnostics and analytics system, built specifically to monitor RPM, detect anomalies, log data, and analyze engine health.

## Features
- **Auto-connect**: Detects ELM327 Bluetooth/USB adapters automatically.
- **Real-Time Visualization**: Flicker-free live plot using `matplotlib`.
- **Engine Analytics**: Detects unstable idle, RPM spikes, sudden drops, and calculates throttle response time.
- **Data Logging**: Auto-saves a clean CSV dataset meant for AI-driven anomaly detection (includes `rpm`, `delta`, and `rolling_avg`).
- **Two Modes**: 
  - `neutral` (Default) : For testing throttle response and smooth idle behavior.
  - `driving` : Detects gear shifts and under-load drops.

## Hardware Requirements
- Python 3.8+
- An OBD-II ELM327 Adapter (Bluetooth/USB/WiFi, paired and connected to your OS)

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Connect Hardware**: Plug the ELM327 adapter into your vehicle's OBD-II port (usually under the steering wheel) and connect it to your computer.

## Usage

Simply run:

```bash
python main.py
```

### Options:
- `--mode driving` : Switch to Driving Mode logic.
- `--no-vis` : Run headlessly without launching the live matplotlib UI (better performance).

### Example Output
```text
==================================================
Starting RevAnalytics OBD-II Monitor
Mode: Neutral
==================================================
Attempting to connect to OBD-II adapter...
Successfully connected to the vehicle.
Entering monitoring loop. Press Ctrl+C to stop.
[14:45:00] RPM:  750 | Δ:    +0 | ➡ Stable    
[14:45:00] RPM:  800 | Δ:   +50 | ➡ Stable    
[14:45:00] RPM: 1500 | Δ:  +700 | 🚀 Spike      | ⚠ RPM Spike Detected!
[14:45:01] RPM: 3200 | Δ: +1700 | ⬆ Increasing  | ⏱ Throttle Response (Idle to 3000): 1.05s
[14:45:01] RPM:  800 | Δ: -2400 | 📉 Drop       | ⚠ Sudden RPM Drop Detected!
```

## System Architecture

The project is modularized into the following components:
- `main.py` - Main orchestration loop with timing control (5 Hz).
- `obd_reader.py` - Background thread for connection lifecycle and async fetching.
- `analyzer.py` - Maintains engine state, history deque, and behavior logic.
- `logger.py` - Buffered CSV writer for telemetry data.
- `visualizer.py` - Handles live rendering with `matplotlib`.
- `utils.py` - Configurations and constants.

## Advanced ML Preparedness

The generated CSVs include a `rolling_avg` and strict delta calculations over 5Hz sampling rate, providing cleanly formatted inputs to train timeseries ML models, such as anomaly detection via `IsolationForest` or `LSTM` networks.

"""
Utility functions and configurations for the OBD-II monitoring system.
"""
from enum import Enum

# --- Configuration Constants ---
SAMPLE_RATE_HZ = 5
SAMPLE_INTERVAL_SEC = 1.0 / SAMPLE_RATE_HZ

# Thresholds
STABLE_RPM_THRESHOLD = 50
SPIKE_RPM_THRESHOLD = 500
DROP_RPM_THRESHOLD = -500

IDLE_MIN_RPM = 700
IDLE_MAX_RPM = 900
UNSTABLE_IDLE_FLUCTUATION = 150

# Log settings
LOG_SAVE_INTERVAL = 100

class EngineStatus(Enum):
    INCREASING = "Increasing"
    DECREASING = "Decreasing"
    STABLE = "Stable"
    SPIKE = "Spike"
    DROP = "Drop"

class OperatingMode(Enum):
    NEUTRAL = "Neutral"
    DRIVING = "Driving"

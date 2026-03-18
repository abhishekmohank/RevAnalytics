"""
Engine Analyzer module for processing RPM data and detecting behavior patterns.
"""
from collections import deque
import time
from utils import (
    STABLE_RPM_THRESHOLD, SPIKE_RPM_THRESHOLD, DROP_RPM_THRESHOLD,
    IDLE_MIN_RPM, IDLE_MAX_RPM, UNSTABLE_IDLE_FLUCTUATION,
    EngineStatus, OperatingMode
)

class EngineAnalyzer:
    def __init__(self, mode=OperatingMode.NEUTRAL):
        self.mode = mode
        self.prev_rpm = None
        self.curr_rpm = None
        
        # For rolling average (let's say over 5 samples -> 1 second)
        self.history = deque(maxlen=5)
        
        # For idle stability detection
        self.idle_history = deque(maxlen=25)  # 5 seconds of data at 5Hz
        
        # Performance tracking
        self.idle_to_high_start_time = None
        self.high_rpm_threshold = 3000

    def process_reading(self, rpm):
        if rpm is None:
            return None, EngineStatus.STABLE, None, []
            
        self.curr_rpm = rpm
        self.history.append(rpm)
        
        rolling_avg = sum(self.history) / len(self.history)
        
        delta = 0
        if self.prev_rpm is not None:
            delta = self.curr_rpm - self.prev_rpm
            
        self.prev_rpm = self.curr_rpm
        
        status = self._determine_status(delta)
        warnings = self._analyze_health(rpm, delta)
        
        return delta, status, rolling_avg, warnings

    def _determine_status(self, delta):
        if abs(delta) <= STABLE_RPM_THRESHOLD:
            return EngineStatus.STABLE
        elif delta > SPIKE_RPM_THRESHOLD:
            return EngineStatus.SPIKE
        elif delta < DROP_RPM_THRESHOLD:
            return EngineStatus.DROP
        elif delta > 0:
            return EngineStatus.INCREASING
        else:
            return EngineStatus.DECREASING

    def _analyze_health(self, rpm, delta):
        warnings = []
        
        # 1. RPM Spike Detection
        if delta > SPIKE_RPM_THRESHOLD:
            warnings.append("⚠ RPM Spike Detected!")
            
        # 2. Sudden Drop Detection
        if delta < DROP_RPM_THRESHOLD:
            warnings.append("⚠ Sudden RPM Drop Detected!")
            
        # 3. Idle Stability Detection
        # Only check if currently in idle range
        if IDLE_MIN_RPM <= rpm <= IDLE_MAX_RPM:
            self.idle_history.append(rpm)
            if len(self.idle_history) == self.idle_history.maxlen:
                fluctuation = max(self.idle_history) - min(self.idle_history)
                if fluctuation > UNSTABLE_IDLE_FLUCTUATION:
                    warnings.append(f"⚠ Unstable Idle Detected! (Fluctuation: {fluctuation:.0f} RPM)")
                    self.idle_history.clear()  # reset to avoid spam
        else:
            self.idle_history.clear()
            
        # 4. Throttle Response (Idle to High RPM)
        if self.mode == OperatingMode.NEUTRAL:
            if self.idle_to_high_start_time is None and IDLE_MIN_RPM <= rpm <= IDLE_MAX_RPM:
                # We are at idle, ready to measure
                pass  # Wait for increase
            elif self.idle_to_high_start_time is None and rpm > IDLE_MAX_RPM and delta > 0:
                # Started accelerating from idle
                self.idle_to_high_start_time = time.time()
                
            if self.idle_to_high_start_time is not None and rpm >= self.high_rpm_threshold:
                elapsed = time.time() - self.idle_to_high_start_time
                warnings.append(f"⏱ Throttle Response (Idle to {self.high_rpm_threshold}): {elapsed:.2f}s")
                self.idle_to_high_start_time = None
            
            # Reset throttle response timer if rpm drops without reaching target
            if self.idle_to_high_start_time is not None and delta < 0 and rpm < self.high_rpm_threshold:
                 self.idle_to_high_start_time = None
        
        # Driving Mode specific logic
        if self.mode == OperatingMode.DRIVING:
            if delta < DROP_RPM_THRESHOLD:
                # Could be a gear shift drop
                warnings.append("⚙ Possible Gear Shift Drop")
                
        return warnings

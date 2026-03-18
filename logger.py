"""
Logger module for the OBD-II monitoring system.
Handles saving data to CSV for ML anomaly detection.
"""
import csv
import os
from datetime import datetime
from utils import LOG_SAVE_INTERVAL

class OBDLogger:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
            
        date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filename = os.path.join(self.log_dir, f"rpm_log_{date_str}.csv")
        
        self.buffer = []
        self.save_interval = LOG_SAVE_INTERVAL
        
        # Initialize file with headers
        with open(self.filename, mode='w', newline='') as f:
            writer = csv.writer(f)
            # Added rolling_avg as an AI-ready feature column
            writer.writerow(["timestamp", "rpm", "delta", "status", "rolling_avg"])
            
    def log_reading(self, timestamp, rpm, delta, status, rolling_avg=None):
        self.buffer.append([timestamp, rpm, delta, status.value, rolling_avg])
        if len(self.buffer) >= self.save_interval:
            self.flush()
            
    def flush(self):
        if not self.buffer:
            return
            
        with open(self.filename, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerows(self.buffer)
            
        self.buffer.clear()
        
    def close(self):
        self.flush()

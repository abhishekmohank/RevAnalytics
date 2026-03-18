"""
Visualizer module for real-time RPM plotting.
"""
import matplotlib.pyplot as plt
from collections import deque
import time

class RPMVisualizer:
    def __init__(self, max_points=100):
        self.max_points = max_points
        self.x_data = deque(maxlen=max_points)
        self.y_data = deque(maxlen=max_points)
        
        plt.ion()  # Turn on interactive mode
        self.fig, self.ax = plt.subplots(figsize=(10, 5))
        self.line, = self.ax.plot([], [], 'b-', linewidth=2)
        
        self.ax.set_title("Real-Time Engine RPM", fontsize=16)
        self.ax.set_xlabel("Time (s)", fontsize=12)
        self.ax.set_ylabel("RPM", fontsize=12)
        self.ax.grid(True)
        
        # Approximate reasonable limits for initial plot
        self.ax.set_ylim(0, 8000)
        
        self.start_time = time.time()
        
    def update(self, rpm):
        if rpm is None:
            return
            
        current_time = time.time() - self.start_time
        self.x_data.append(current_time)
        self.y_data.append(rpm)
        
        self.line.set_data(self.x_data, self.y_data)
        
        # Adjust x-axis to follow the data
        if len(self.x_data) > 1:
            self.ax.set_xlim(max(0, self.x_data[-1] - 20), self.x_data[-1] + 1) # ~20 sec rolling window
            
        # Optional auto-Y scale adjusting instead of fixed 8000 bounds
        if max(self.y_data) > 7000:
            self.ax.set_ylim(0, max(self.y_data) + 1000)
            
        # Draw and flush to avoid flicker
        try:
            self.fig.canvas.draw()
            self.fig.canvas.flush_events()
        except:
            # Handle window closure gracefully
            pass
        
    def close(self):
        plt.ioff()
        plt.close(self.fig)

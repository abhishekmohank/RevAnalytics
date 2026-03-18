"""
OBD-II Reader Module.
Handles connection, auto-reconnection, and async fetching of RPM data.
"""
import obd
from obd import OBDStatus
import time
import threading

class OBDReader:
    def __init__(self, sample_rate_hz=5):
        self.sample_interval = 1.0 / sample_rate_hz
        self.connection = None
        self.is_connected = False
        
        self.running = False
        self.thread = None
        self.latest_rpm = None
        self.lock = threading.Lock()
        
    def connect(self):
        print("Attempting to connect to OBD-II adapter...")
        try:
            # obd.OBD() without arguments will try to auto-detect the port
            # Fast=False ensures full initialization
            self.connection = obd.OBD() 
            
            if self.connection.status() == OBDStatus.CAR_CONNECTED:
                print("Successfully connected to the vehicle.")
                self.is_connected = True
                return True
            else:
                print("Failed to connect: Adapter found but not connected to car, or no adapter found.")
                # We will still set to False so event loop keeps retrying
                self.is_connected = False
                return False
        except Exception as e:
            print(f"Error during OBD connection: {e}")
            self.is_connected = False
            return False
            
    def start(self):
        """Starts the background thread to fetch data."""
        if not self.is_connected:
            self.connect()
            
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        
    def stop(self):
        """Stops the reader safely."""
        self.running = False
        if self.thread:
            self.thread.join()
        if self.connection and self.is_connected:
            self.connection.close()
            
    def _loop(self):
        """Background loop to fetch RPM and handle auto-reconnect."""
        while self.running:
            try:
                if not self.is_connected or self.connection is None or self.connection.status() != OBDStatus.CAR_CONNECTED:
                    print("Connection lost or not established. Trying to connect...")
                    self.connect()
                    time.sleep(2)
                    continue
                    
                # Fetch RPM
                response = self.connection.query(obd.commands.RPM)
                
                with self.lock:
                    if not response.is_null():
                        self.latest_rpm = response.value.magnitude
                    else:
                        self.latest_rpm = None
            except Exception as e:
                print(f"Error reading RPM: {e}")
                self.is_connected = False
                
            time.sleep(self.sample_interval)
            
    def get_latest_rpm(self):
        """Returns the most recent RPM value fetched."""
        with self.lock:
            return self.latest_rpm

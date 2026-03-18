"""
Main orchestration script for Real-Time OBD-II RPM Monitoring System.
"""
import time
import argparse
from datetime import datetime

from obd_reader import OBDReader
from analyzer import EngineAnalyzer
from visualizer import RPMVisualizer
from logger import OBDLogger
from utils import SAMPLE_INTERVAL_SEC, OperatingMode

def main():
    parser = argparse.ArgumentParser(description="Real-Time OBD-II RPM Monitor")
    parser.add_argument("--mode", choices=["neutral", "driving"], default="neutral", 
                        help="Operating mode (neutral test vs driving)")
    parser.add_argument("--no-vis", action="store_true", help="Disable visualization")
    args = parser.parse_args()
    
    op_mode = OperatingMode.DRIVING if args.mode == "driving" else OperatingMode.NEUTRAL
    
    print("="*50)
    print(f"Starting RevAnalytics OBD-II Monitor")
    print(f"Mode: {op_mode.value}")
    print("="*50)
    
    # Initialize components
    reader = OBDReader()
    analyzer = EngineAnalyzer(mode=op_mode)
    logger = OBDLogger()
    visualizer = None if args.no_vis else RPMVisualizer()
    
    # Start reader in background
    reader.start()
    
    print("Entering monitoring loop. Press Ctrl+C to stop.")
    
    try:
        while True:
            start_loop = time.time()
            
            # 1. Fetch RPM
            rpm = reader.get_latest_rpm()
            timestamp = datetime.now().isoformat()
            
            if rpm is not None:
                # 2. Analyze
                delta, status, rolling_avg, warnings = analyzer.process_reading(rpm)
                
                # 3. Log
                logger.log_reading(timestamp, rpm, delta, status, rolling_avg)
                
                # 4. CLI Output
                status_icon = "⬆" if status.value == "Increasing" else "⬇" if status.value == "Decreasing" else "➡"
                if status.value == "Spike":
                    status_icon = "🚀"
                elif status.value == "Drop":
                    status_icon = "📉"
                    
                print(f"[{timestamp[11:19]}] RPM: {rpm:4.0f} | Δ: {delta:+5.0f} | {status_icon} {status.value:10}", end="")
                
                if warnings:
                    print(f" | {' | '.join(warnings)}")
                else:
                    print()
                    
                # 5. Visualize
                if visualizer:
                    visualizer.update(rpm)
            else:
                # No data yet or connection lost
                pass
                
            # Maintain sample rate
            elapsed = time.time() - start_loop
            sleep_time = max(0, SAMPLE_INTERVAL_SEC - elapsed)
            time.sleep(sleep_time)
            
    except KeyboardInterrupt:
        print("\nStopping monitor...")
    finally:
        reader.stop()
        logger.close()
        if visualizer:
            visualizer.close()
        print("Data logged successfully. Done.")

if __name__ == "__main__":
    main()

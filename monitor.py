#!/usr/bin/env python3
"""
Monitor โดรนแบบง่ายๆ
รัน: python3 monitor.py
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import BatteryState
from ardupilot_msgs.msg import Status

class DroneMonitor(Node):
    def __init__(self):
        super().__init__('drone_monitor')
        
        self.pose_sub = self.create_subscription(
            PoseStamped, '/ap/pose/filtered', self.pose_callback, 10)
        self.battery_sub = self.create_subscription(
            BatteryState, '/ap/battery', self.battery_callback, 10)
        self.status_sub = self.create_subscription(
            Status, '/ap/status', self.status_callback, 10)
        
        self.timer = self.create_timer(1.0, self.print_status)
        
        self.altitude = 0.0
        self.battery = 0.0
        self.armed = False
        self.mode = "UNKNOWN"
        
    def pose_callback(self, msg):
        self.altitude = msg.pose.position.z
        
    def battery_callback(self, msg):
        self.battery = msg.voltage
        
    def status_callback(self, msg):
        self.armed = msg.armed
        self.mode = msg.mode
    
    def print_status(self):
        print(f"\r🚁 Altitude: {self.altitude:6.2f}m | "
              f"🔋 Battery: {self.battery:5.2f}V | "
              f"{'✅ ARMED' if self.armed else '❌ DISARMED'} | "
              f"Mode: {self.mode:8s}", end='', flush=True)

def main():
    rclpy.init()
    monitor = DroneMonitor()
    
    print("=== Drone Monitor Started ===")
    print("Press Ctrl+C to exit")
    
    try:
        rclpy.spin(monitor)
    except KeyboardInterrupt:
        print("\n=== Monitor Stopped ===")
    finally:
        monitor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

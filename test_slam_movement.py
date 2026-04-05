#!/usr/bin/env python3
"""
Test script to move drone and create SLAM map
Run this after:
1. ros2 launch ~/ardu_ws/iris_kmitl.launch.py
2. ros2 launch ~/ardu_ws/slam_toolbox.launch.py
3. Arm and takeoff the drone in MAVProxy
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time

class DroneMover(Node):
    def __init__(self):
        super().__init__('drone_mover')
        self.publisher = self.create_publisher(Twist, '/ap/cmd_vel', 10)
        self.get_logger().info('Drone Mover Node Started!')
        
    def move_forward(self, speed=0.5, duration=3.0):
        """Move forward"""
        self.get_logger().info(f'Moving forward at {speed} m/s for {duration}s')
        msg = Twist()
        msg.linear.x = speed
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.publisher.publish(msg)
            time.sleep(0.1)
        
        self.stop()
        
    def move_backward(self, speed=0.5, duration=3.0):
        """Move backward"""
        self.get_logger().info(f'Moving backward at {speed} m/s for {duration}s')
        msg = Twist()
        msg.linear.x = -speed
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.publisher.publish(msg)
            time.sleep(0.1)
        
        self.stop()
        
    def move_left(self, speed=0.5, duration=2.0):
        """Move left"""
        self.get_logger().info(f'Moving left at {speed} m/s for {duration}s')
        msg = Twist()
        msg.linear.y = speed
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.publisher.publish(msg)
            time.sleep(0.1)
        
        self.stop()
        
    def move_right(self, speed=0.5, duration=2.0):
        """Move right"""
        self.get_logger().info(f'Moving right at {speed} m/s for {duration}s')
        msg = Twist()
        msg.linear.y = -speed
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.publisher.publish(msg)
            time.sleep(0.1)
        
        self.stop()
        
    def rotate_left(self, speed=0.3, duration=3.0):
        """Rotate left (counter-clockwise)"""
        self.get_logger().info(f'Rotating left at {speed} rad/s for {duration}s')
        msg = Twist()
        msg.angular.z = speed
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.publisher.publish(msg)
            time.sleep(0.1)
        
        self.stop()
        
    def rotate_right(self, speed=0.3, duration=3.0):
        """Rotate right (clockwise)"""
        self.get_logger().info(f'Rotating right at {speed} rad/s for {duration}s')
        msg = Twist()
        msg.angular.z = -speed
        
        start_time = time.time()
        while time.time() - start_time < duration:
            self.publisher.publish(msg)
            time.sleep(0.1)
        
        self.stop()
        
    def stop(self):
        """Stop all movement"""
        msg = Twist()
        self.publisher.publish(msg)
        time.sleep(0.5)
        
    def square_pattern(self):
        """Move in a square pattern to create map"""
        self.get_logger().info('========================================')
        self.get_logger().info('Starting SQUARE pattern for SLAM mapping')
        self.get_logger().info('========================================')
        
        # Square pattern
        for i in range(4):
            self.get_logger().info(f'Side {i+1}/4')
            self.move_forward(speed=0.5, duration=4.0)
            time.sleep(1)
            self.rotate_left(speed=0.3, duration=2.5)
            time.sleep(1)
        
        self.get_logger().info('Square pattern complete!')
        
    def exploration_pattern(self):
        """Exploration pattern for comprehensive mapping"""
        self.get_logger().info('========================================')
        self.get_logger().info('Starting EXPLORATION pattern')
        self.get_logger().info('========================================')
        
        # Forward and rotate scan
        self.move_forward(speed=0.4, duration=3.0)
        time.sleep(1)
        self.rotate_left(speed=0.3, duration=5.0)  # Full rotation for scanning
        time.sleep(1)
        
        # Move left
        self.move_left(speed=0.4, duration=2.0)
        time.sleep(1)
        self.rotate_right(speed=0.3, duration=2.5)
        time.sleep(1)
        
        # Move forward
        self.move_forward(speed=0.4, duration=3.0)
        time.sleep(1)
        
        # Move right
        self.move_right(speed=0.4, duration=2.0)
        time.sleep(1)
        
        # Return with backward
        self.move_backward(speed=0.4, duration=3.0)
        time.sleep(1)
        
        self.get_logger().info('Exploration complete!')

def main(args=None):
    rclpy.init(args=args)
    
    mover = DroneMover()
    
    print("\n" + "="*50)
    print("DRONE SLAM MAPPING TEST")
    print("="*50)
    print("\nBefore running this script, make sure:")
    print("1. Gazebo is running: ros2 launch ~/ardu_ws/iris_kmitl.launch.py")
    print("2. SLAM Toolbox is running: ros2 launch ~/ardu_ws/slam_toolbox.launch.py")
    print("3. Drone is ARMED and at altitude 2m")
    print("\nIn MAVProxy, run:")
    print("  mode GUIDED")
    print("  arm throttle")
    print("  takeoff 2")
    print("\n" + "="*50)
    
    input("\nPress ENTER when drone is ready at 2m altitude...")
    
    print("\nChoose movement pattern:")
    print("1. Square pattern (simple, 4 sides)")
    print("2. Exploration pattern (comprehensive)")
    print("3. Manual control (move with keyboard)")
    
    choice = input("\nEnter choice (1/2/3): ").strip()
    
    try:
        if choice == "1":
            mover.square_pattern()
        elif choice == "2":
            mover.exploration_pattern()
        elif choice == "3":
            print("\nManual Control Mode:")
            print("Commands:")
            print("  w - forward")
            print("  s - backward")
            print("  a - left")
            print("  d - right")
            print("  q - rotate left")
            print("  e - rotate right")
            print("  x - stop")
            print("  0 - exit")
            
            while True:
                cmd = input("\nCommand: ").strip().lower()
                if cmd == 'w':
                    mover.move_forward(0.5, 2.0)
                elif cmd == 's':
                    mover.move_backward(0.5, 2.0)
                elif cmd == 'a':
                    mover.move_left(0.5, 2.0)
                elif cmd == 'd':
                    mover.move_right(0.5, 2.0)
                elif cmd == 'q':
                    mover.rotate_left(0.3, 2.0)
                elif cmd == 'e':
                    mover.rotate_right(0.3, 2.0)
                elif cmd == 'x':
                    mover.stop()
                elif cmd == '0':
                    break
        
        print("\n" + "="*50)
        print("Movement complete!")
        print("Check RViz to see the map created by SLAM Toolbox")
        print("To save the map, run:")
        print("  cd ~/ardu_ws")
        print("  ./save_map.sh my_drone_map")
        print("="*50 + "\n")
        
    except KeyboardInterrupt:
        print("\nStopping...")
        mover.stop()
    
    mover.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

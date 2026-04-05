#!/usr/bin/env python3
"""
Xbox 360 Joystick Controller for ArduPilot Drone
ควบคุมโดรนด้วยจอย Xbox 360 pad
Device: 045e-028e-Microsoft X-Box 360 pad
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from geometry_msgs.msg import Twist
from ardupilot_msgs.srv import ArmMotors, ModeSwitch
import math


class XboxDroneController(Node):
    # ArduCopter mode numbers
    MODE_STABILIZE = 0
    MODE_ACRO = 1
    MODE_ALT_HOLD = 2
    MODE_AUTO = 3
    MODE_GUIDED = 4
    MODE_LOITER = 5
    MODE_RTL = 6
    MODE_CIRCLE = 7
    MODE_LAND = 9
    MODE_DRIFT = 11
    MODE_SPORT = 13
    MODE_FLIP = 14
    MODE_AUTOTUNE = 15
    MODE_POSHOLD = 16
    MODE_BRAKE = 17
    MODE_THROW = 18
    MODE_AVOID_ADSB = 19
    MODE_GUIDED_NOGPS = 20
    MODE_SMART_RTL = 21
    MODE_FLOWHOLD = 22
    MODE_FOLLOW = 23
    MODE_ZIGZAG = 24
    MODE_SYSTEMID = 25
    MODE_AUTOROTATE = 26
    MODE_AUTO_RTL = 27
    
    def __init__(self):
        super().__init__('xbox_drone_controller')
        
        # Subscribe to joy topic from joy_node
        self.joy_sub = self.create_subscription(
            Joy, 
            'joy', 
            self.joy_callback, 
            10
        )
        
        # Publisher to /ap/cmd_vel for velocity control
        self.cmd_vel_pub = self.create_publisher(
            Twist,
            '/ap/cmd_vel',
            10
        )
        
        # Service clients for arm/disarm and mode switch
        self.arm_client = self.create_client(ArmMotors, '/ap/arm_motors')
        self.mode_client = self.create_client(ModeSwitch, '/ap/mode_switch')
        
        # State tracking
        self.last_arm_button = 0
        self.last_mode_button = 0
        self.last_rtl_button = 0
        self.last_land_button = 0
        self.is_armed = False
        self.current_mode = self.MODE_GUIDED
        self.current_mode_name = "GUIDED"
        
        # Control parameters
        self.max_linear_speed = 2.0  # m/s
        self.max_angular_speed = 1.0  # rad/s
        self.deadzone = 0.1
        
        self.get_logger().info('🎮 Xbox Drone Controller Started!')
        self.get_logger().info('📌 Controls:')
        self.get_logger().info('  Left Stick: Roll (L/R) + Pitch (F/B)')
        self.get_logger().info('  Right Stick: Yaw (L/R) + Throttle (U/D)')
        self.get_logger().info('  A Button: Arm/Disarm')
        self.get_logger().info('  B Button: Mode Switch (GUIDED/LOITER)')
        self.get_logger().info('  X Button: RTL (Return to Launch)')
        self.get_logger().info('  Y Button: Land')
        self.get_logger().info('')
        self.get_logger().warn('⚠️  ความสำคัช: โดรนต้อง Arm + Takeoff ก่อน!')
        self.get_logger().warn('   1. ใช้ MAVProxy: arm throttle force')
        self.get_logger().warn('   2. ใช้ MAVProxy: takeoff 3')
        self.get_logger().warn('   3. Mode ต้องเป็น GUIDED')
        
    def apply_deadzone(self, value):
        """Apply deadzone to joystick value"""
        if abs(value) < self.deadzone:
            return 0.0
        return value
    
    def joy_callback(self, msg):
        """Process joystick input and send commands to drone"""
        
        # Xbox 360 axis mapping (ตรวจสอบจาก test_xbox_joy.py)
        # axes[0] = Left stick horizontal (roll ซ้าย/ขวา)
        # axes[1] = Left stick vertical (pitch หน้า/หลัง)
        # axes[3] = Right stick horizontal (yaw หมุนซ้าย/ขวา)
        # axes[4] = Right stick vertical (throttle ขึ้น/ลง)
        
        if len(msg.axes) >= 5:
            # อ่านค่าจาก joystick และใช้ deadzone
            roll = self.apply_deadzone(-msg.axes[0])  # Invert: ซ้าย=+, ขวา=-
            pitch = self.apply_deadzone(-msg.axes[1])  # Invert: หน้า=+, หลัง=-
            yaw = self.apply_deadzone(-msg.axes[3])    # Invert: ซ้าย=+, ขวา=-
            throttle = self.apply_deadzone(-msg.axes[4])  # Invert: ขึ้น=+, ลง=-
            
            # Create and publish Twist message
            twist = Twist()
            
            # Linear velocities (in body frame)
            # X = Forward/Backward (หน้า/หลัง)
            # Y = Left/Right (ซ้าย/ขวา)
            # Z = Up/Down (ขึ้น/ลง)
            twist.linear.x = pitch * self.max_linear_speed     # Left Stick ↑↓
            twist.linear.y = roll * self.max_linear_speed      # Left Stick ←→
            twist.linear.z = throttle * self.max_linear_speed  # Right Stick ↑↓
            
            # Angular velocity (yaw = หมุน)
            twist.angular.z = yaw * self.max_angular_speed     # Right Stick ←→
            
            self.cmd_vel_pub.publish(twist)
            
            # Debug: log non-zero movements
            if abs(roll) > 0 or abs(pitch) > 0 or abs(yaw) > 0 or abs(throttle) > 0:
                self.get_logger().info(
                    f'🎮 Roll:{roll:+.2f} Pitch:{pitch:+.2f} '
                    f'Throttle:{throttle:+.2f} Yaw:{yaw:+.2f}',
                    throttle_duration_sec=0.5
                )
        
        # Button handling (only on button press, not release)
        if len(msg.buttons) >= 4:
            # A button (0) - Arm/Disarm
            if msg.buttons[0] == 1 and self.last_arm_button == 0:
                self.toggle_arm()
            self.last_arm_button = msg.buttons[0]
            
            # B button (1) - Mode switch
            if msg.buttons[1] == 1 and self.last_mode_button == 0:
                self.switch_mode()
            self.last_mode_button = msg.buttons[1]
            
            # X button (2) - RTL
            if msg.buttons[2] == 1 and self.last_rtl_button == 0:
                self.rtl_mode()
            self.last_rtl_button = msg.buttons[2]
            
            # Y button (3) - Land
            if msg.buttons[3] == 1 and self.last_land_button == 0:
                self.land_mode()
            self.last_land_button = msg.buttons[3]
    
    def toggle_arm(self):
        """Toggle arm/disarm state"""
        if not self.arm_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn('⚠️  Arm service not available')
            return
        
        action = "ARM" if not self.is_armed else "DISARM"
        self.get_logger().info(f'🔧 Attempting to {action}...')
        
        request = ArmMotors.Request()
        request.arm = not self.is_armed
        
        future = self.arm_client.call_async(request)
        future.add_done_callback(self.arm_response_callback)
    
    def arm_response_callback(self, future):
        """Handle arm/disarm response"""
        try:
            response = future.result()
            if response.result:
                self.is_armed = not self.is_armed
                status = "✅ ARMED" if self.is_armed else "❌ DISARMED"
                self.get_logger().info(f'{status}')
            else:
                action = "arm" if not self.is_armed else "disarm"
                self.get_logger().error(f'❌ Failed to {action} motors')
                self.get_logger().warn('💡 Try these solutions:')
                self.get_logger().warn('   1. Use MAVProxy: arm throttle force')
                self.get_logger().warn('   2. Set: param set ARMING_CHECK 0')
                self.get_logger().warn('   3. Check mode is GUIDED: mode GUIDED')
                self.get_logger().warn('   4. Check pre-arm conditions')
        except Exception as e:
            self.get_logger().error(f'❌ Arm service call failed: {e}')
    
    def switch_mode(self):
        """Switch between GUIDED and LOITER modes"""
        if self.current_mode == self.MODE_GUIDED:
            self.set_mode(self.MODE_LOITER, "LOITER")
        else:
            self.set_mode(self.MODE_GUIDED, "GUIDED")
    
    def rtl_mode(self):
        """Set RTL (Return to Launch) mode"""
        self.set_mode(self.MODE_RTL, "RTL")
    
    def land_mode(self):
        """Set LAND mode"""
        self.set_mode(self.MODE_LAND, "LAND")
    
    def set_mode(self, mode_num, mode_name):
        """Set flight mode
        Args:
            mode_num (int): ArduCopter mode number
            mode_name (str): Mode name for logging
        """
        if not self.mode_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn('⚠️  Mode switch service not available')
            return
        
        request = ModeSwitch.Request()
        request.mode = mode_num  # Use integer mode number
        
        future = self.mode_client.call_async(request)
        future.add_done_callback(lambda f: self.mode_response_callback(f, mode_num, mode_name))
    
    def mode_response_callback(self, future, mode_num, mode_name):
        """Handle mode switch response"""
        try:
            response = future.result()
            if response.status:
                self.current_mode = mode_num
                self.current_mode_name = mode_name
                self.get_logger().info(f'✈️  Mode changed to: {mode_name} ({mode_num})')
            else:
                self.get_logger().error(f'❌ Failed to change mode to {mode_name}')
        except Exception as e:
            self.get_logger().error(f'❌ Mode service call failed: {e}')


def main(args=None):
    rclpy.init(args=args)
    controller = XboxDroneController()
    
    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        controller.get_logger().info('🛑 Xbox Controller Stopped')
        controller.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

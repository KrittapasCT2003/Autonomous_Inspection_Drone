#!/usr/bin/env python3
"""
ทดสอบและแสดงค่าจอย Xbox 360 แบบละเอียด
ใช้เพื่อเข้าใจว่า axes และ buttons แต่ละตัวคืออะไร
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
import sys
import os


class JoyTester(Node):
    def __init__(self):
        super().__init__('joy_tester')
        
        self.joy_sub = self.create_subscription(
            Joy, 
            'joy', 
            self.joy_callback, 
            10
        )
        
        self.prev_axes = None
        self.prev_buttons = None
        
        print("\n" + "="*70)
        print("🎮 Xbox 360 Joystick Tester")
        print("="*70)
        print("\nคำแนะนำ:")
        print("  - เคลื่อนไหว stick หรือกดปุ่มทีละอัน")
        print("  - ดูว่า axes/buttons ตัวไหนเปลี่ยนแปลง")
        print("  - กด Ctrl+C เพื่อออก")
        print("\n" + "="*70 + "\n")
        
        self.get_logger().info('🎮 กำลังรอข้อมูลจาก /joy topic...')
    
    def joy_callback(self, msg):
        """แสดงค่าจอยแบบละเอียด"""
        
        # Clear screen (optional)
        # os.system('clear')
        
        print("\n" + "─"*70)
        print(f"⏰ Timestamp: {msg.header.stamp.sec}.{msg.header.stamp.nanosec}")
        print("─"*70)
        
        # แสดง Axes
        print("\n📊 AXES (แกนควบคุม):")
        print("─"*70)
        
        axes_names = [
            "axes[0] = Left Stick ← → (Roll)",
            "axes[1] = Left Stick ↑ ↓ (Pitch)",
            "axes[2] = LT Trigger",
            "axes[3] = Right Stick ← → (Yaw)",
            "axes[4] = Right Stick ↑ ↓ (Throttle)",
            "axes[5] = RT Trigger",
            "axes[6] = D-pad ← →",
            "axes[7] = D-pad ↑ ↓",
        ]
        
        for i, value in enumerate(msg.axes):
            name = axes_names[i] if i < len(axes_names) else f"axes[{i}]"
            
            # แสดงว่าเปลี่ยนแปลงหรือไม่
            changed = ""
            if self.prev_axes and i < len(self.prev_axes):
                if abs(value - self.prev_axes[i]) > 0.01:
                    changed = " ⚠️  CHANGED!"
            
            # สร้าง bar graph
            bar_length = 20
            if value >= 0:
                bar = "─" * int(bar_length/2) + "█" * int(value * bar_length/2)
            else:
                bar = "█" * int(abs(value) * bar_length/2) + "─" * int(bar_length/2)
            
            print(f"  {name:40s} = {value:+7.3f} [{bar:20s}]{changed}")
        
        # แสดง Buttons
        print("\n🔘 BUTTONS (ปุ่มกด):")
        print("─"*70)
        
        button_names = [
            "button[0] = A",
            "button[1] = B", 
            "button[2] = X",
            "button[3] = Y",
            "button[4] = LB (Left Bumper)",
            "button[5] = RB (Right Bumper)",
            "button[6] = Back",
            "button[7] = Start",
            "button[8] = Xbox",
            "button[9] = Left Stick Press",
            "button[10] = Right Stick Press",
        ]
        
        for i, value in enumerate(msg.buttons):
            name = button_names[i] if i < len(button_names) else f"button[{i}]"
            
            # แสดงว่าเปลี่ยนแปลงหรือไม่
            changed = ""
            status = "🔴 PRESSED" if value == 1 else "⚪ Released"
            
            if self.prev_buttons and i < len(self.prev_buttons):
                if value != self.prev_buttons[i]:
                    changed = " ⚠️  CHANGED!"
            
            print(f"  {name:40s} = {status}{changed}")
        
        # วิเคราะห์การเคลื่อนที่
        print("\n🚁 การควบคุมโดรน:")
        print("─"*70)
        
        if len(msg.axes) >= 5:
            roll = -msg.axes[0]
            pitch = -msg.axes[1]
            yaw = -msg.axes[3]
            throttle = -msg.axes[4]
            
            movements = []
            
            # Roll (ซ้าย/ขวา)
            if abs(roll) > 0.1:
                direction = "ขวา →" if roll > 0 else "← ซ้าย"
                movements.append(f"Roll: {direction} ({roll:+.2f})")
            
            # Pitch (หน้า/หลัง)
            if abs(pitch) > 0.1:
                direction = "หน้า ↑" if pitch > 0 else "↓ หลัง"
                movements.append(f"Pitch: {direction} ({pitch:+.2f})")
            
            # Yaw (หมุนซ้าย/ขวา)
            if abs(yaw) > 0.1:
                direction = "หมุนขวา ⟳" if yaw > 0 else "⟲ หมุนซ้าย"
                movements.append(f"Yaw: {direction} ({yaw:+.2f})")
            
            # Throttle (ขึ้น/ลง)
            if abs(throttle) > 0.1:
                direction = "ขึ้น ⬆" if throttle > 0 else "⬇ ลง"
                movements.append(f"Throttle: {direction} ({throttle:+.2f})")
            
            if movements:
                for movement in movements:
                    print(f"  ✈️  {movement}")
            else:
                print("  ⏸️  ไม่มีการเคลื่อนไหว (stick อยู่กลาง)")
        
        print("\n" + "="*70)
        
        # เก็บค่าปัจจุบันไว้เปรียบเทียบ
        self.prev_axes = list(msg.axes)
        self.prev_buttons = list(msg.buttons)


def main(args=None):
    rclpy.init(args=args)
    tester = JoyTester()
    
    try:
        rclpy.spin(tester)
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("🛑 Joy Tester หยุดทำงาน")
        print("="*70)
        print("\n📝 สรุป Xbox 360 Controller Mapping:")
        print("\nLeft Stick:")
        print("  axes[0] (← →) = Roll - บินซ้าย/ขวา")
        print("  axes[1] (↑ ↓) = Pitch - บินหน้า/หลัง")
        print("\nRight Stick:")
        print("  axes[3] (← →) = Yaw - หมุนซ้าย/ขวา")
        print("  axes[4] (↑ ↓) = Throttle - ขึ้น/ลง")
        print("\nButtons:")
        print("  button[0] = A")
        print("  button[1] = B")
        print("  button[2] = X")
        print("  button[3] = Y")
        print("\n")
    finally:
        tester.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()

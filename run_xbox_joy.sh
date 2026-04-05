#!/bin/bash
# สคริปต์สำหรับรัน Xbox Joystick Controller แบบง่าย
#
# วิธีใช้:
#   chmod +x run_xbox_joy.sh
#   ./run_xbox_joy.sh

echo "════════════════════════════════════════════════════"
echo "🎮 Xbox 360 Joystick Controller for ArduPilot Drone"
echo "════════════════════════════════════════════════════"
echo ""

# Check if joystick is connected
if [ ! -e /dev/input/js0 ]; then
    echo "❌ ไม่พบจอยสติ๊ก!"
    echo "กรุณาเสียบจอย Xbox 360 แล้วลองใหม่"
    echo ""
    echo "ตรวจสอบด้วย: ls -la /dev/input/js*"
    exit 1
fi

echo "✅ พบจอยสติ๊กที่ /dev/input/js0"
echo ""

# Check joystick info
if command -v jstest &> /dev/null; then
    echo "📊 ข้อมูลจอยสติ๊ก:"
    jstest --normal /dev/input/js0 2>&1 | head -n 3
    echo ""
else
    echo "ℹ️  ติดตั้ง joystick tools: sudo apt install joystick"
    echo ""
fi

# Source ROS2 workspace
echo "🔧 กำลัง source ROS2 workspace..."
cd ~/ardu_ws
source install/setup.bash

echo ""
echo "════════════════════════════════════════════════════"
echo "🚁 การควบคุมโดรน:"
echo "════════════════════════════════════════════════════"
echo "  Left Stick:"
echo "    ← → : Roll (บินซ้าย/ขวา)"
echo "    ↑ ↓ : Pitch (บินหน้า/หลัง)"
echo ""
echo "  Right Stick:"  
echo "    ← → : Yaw (หมุนซ้าย/ขวา)"
echo "    ↑ ↓ : Throttle (ขึ้น/ลง)"
echo ""
echo "  Buttons:"
echo "    🅰️  A     : Arm/Disarm มอเตอร์"
echo "    🅱️  B     : สลับโหมด GUIDED/LOITER"
echo "    ❎  X     : RTL (กลับบ้าน)"
echo "    🅼️  Y     : Land (ลงจอด)"
echo "════════════════════════════════════════════════════"
echo ""
echo "กด Ctrl+C เพื่อหยุด"
echo ""

# Run joy_node and controller in parallel
ros2 run joy joy_node &
JOY_PID=$!

sleep 2

python3 ~/ardu_ws/xbox_drone_controller.py &
CONTROLLER_PID=$!

# Wait for both processes
wait $JOY_PID $CONTROLLER_PID

echo ""
echo "🛑 Xbox Controller หยุดทำงาน"

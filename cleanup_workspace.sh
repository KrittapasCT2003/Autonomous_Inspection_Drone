#!/bin/bash
# สคริปต์ทำความสะอาด workspace

echo "🧹 กำลังทำความสะอาด workspace..."
echo ""

cd ~/ardu_ws

# สร้างโฟลเดอร์เก็บไฟล์เก่า
mkdir -p archive/{old_scripts,logs,dumps}

# นับจำนวนไฟล์
dumps=$(ls -1 dumpcore.* dumpstack.* 2>/dev/null | wc -l)
logs=$(ls -1 *.tlog* 2>/dev/null | wc -l)
frames=$(ls -1 frames_* 2>/dev/null | wc -l)

echo "พบไฟล์ที่จะย้าย:"
echo "  - Crash dumps: $dumps ไฟล์"
echo "  - Log files: $logs ไฟล์"
echo "  - Frame outputs: $frames ไฟล์"
echo ""

# ย้ายไฟล์
echo "📦 ย้าย crash dumps..."
mv dumpcore.* dumpstack.* archive/dumps/ 2>/dev/null

echo "📦 ย้าย log files..."
mv *.tlog* archive/logs/ 2>/dev/null

echo "📦 ย้าย frame outputs..."
mv frames_*.gv frames_*.pdf archive/logs/ 2>/dev/null

echo "📦 ย้าย scripts เก่า..."
mv iris_simple.launch.py archive/old_scripts/ 2>/dev/null
mv configure_slam_params.py archive/old_scripts/ 2>/dev/null
mv fix_params.sh archive/old_scripts/ 2>/dev/null
mv install_gazebo.sh archive/old_scripts/ 2>/dev/null

echo ""
echo "✅ เสร็จสิ้น!"
echo ""
echo "📂 ไฟล์ถูกย้ายไปที่:"
echo "   ~/ardu_ws/archive/"
echo ""
echo "ไฟล์สำคัญที่เหลืออยู่:"
echo "  ✓ iris_maze_simple.launch.py"
echo "  ✓ iris_maze_lidar.launch.py"
echo "  ✓ mav.parm"
echo "  ✓ iris_maze_bridge.yaml"
echo "  ✓ slam_view.rviz"
echo "  ✓ *.md (documentation)"
echo "  ✓ *.sh (helper scripts)"
echo ""

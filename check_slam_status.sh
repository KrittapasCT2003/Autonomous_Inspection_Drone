#!/bin/bash
# Simple test to move drone and check if map is being created

echo "========================================"
echo "SLAM Map Creation Test"
echo "========================================"
echo ""

# Source ROS 2
source ~/ardu_ws/install/setup.bash

echo "Step 1: Checking if SLAM Toolbox is running..."
if ros2 node list | grep -q slam_toolbox; then
    echo "✅ SLAM Toolbox is running"
else
    echo "❌ SLAM Toolbox is NOT running!"
    echo "   Please run: ros2 launch ~/ardu_ws/slam_toolbox.launch.py"
    exit 1
fi

echo ""
echo "Step 2: Checking /scan topic..."
SCAN_RATE=$(timeout 3 ros2 topic hz /scan 2>&1 | grep "average rate" | head -1 | awk '{print $3}')
if [ ! -z "$SCAN_RATE" ]; then
    echo "✅ /scan topic active at ${SCAN_RATE} Hz"
else
    echo "❌ /scan topic not publishing"
    exit 1
fi

echo ""
echo "Step 3: Checking current map size..."
MAP_DATA=$(timeout 2 ros2 topic echo /map --once 2>&1)
WIDTH=$(echo "$MAP_DATA" | grep "width:" | awk '{print $2}')
HEIGHT=$(echo "$MAP_DATA" | grep "height:" | awk '{print $2}')
echo "Current map size: ${WIDTH}x${HEIGHT}"

if [ "$WIDTH" == "0" ] || [ -z "$WIDTH" ]; then
    echo "⚠️  Map is empty - drone needs to move!"
else
    echo "✅ Map is being created!"
fi

echo ""
echo "Step 4: Checking TF transforms..."
if timeout 2 ros2 run tf2_ros tf2_echo map odom >/dev/null 2>&1; then
    echo "✅ map -> odom transform exists"
else
    echo "⚠️  map -> odom transform not found"
fi

if timeout 2 ros2 run tf2_ros tf2_echo odom base_link >/dev/null 2>&1; then
    echo "✅ odom -> base_link transform exists"
else
    echo "⚠️  odom -> base_link transform not found"
fi

if timeout 2 ros2 run tf2_ros tf2_echo base_link base_scan >/dev/null 2>&1; then
    echo "✅ base_link -> base_scan transform exists"
else
    echo "⚠️  base_link -> base_scan transform not found"
fi

echo ""
echo "========================================"
echo "Test Result Summary:"
echo "========================================"

if [ "$WIDTH" == "0" ] || [ -z "$WIDTH" ]; then
    echo ""
    echo "❌ MAP IS EMPTY - Drone has not moved enough!"
    echo ""
    echo "SOLUTION:"
    echo "1. Make sure drone is ARMED and flying at 2m"
    echo "   In MAVProxy:"
    echo "     mode GUIDED"
    echo "     arm throttle"
    echo "     takeoff 2"
    echo ""
    echo "2. Move the drone to create map:"
    echo "   Option A - Use test script:"
    echo "     python3 ~/ardu_ws/test_slam_movement.py"
    echo ""
    echo "   Option B - Manual ROS 2 commands:"
    echo "     ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist \"{linear: {x: 0.5}}\" --once"
    echo "     sleep 3"
    echo "     ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist \"{angular: {z: 0.3}}\" --once"
    echo ""
    echo "3. Watch RViz - map should appear as white/black/gray"
    echo ""
else
    echo ""
    echo "✅ MAP IS BEING CREATED!"
    echo ""
    echo "Map size: ${WIDTH}x${HEIGHT} pixels"
    echo "Continue moving the drone to expand the map."
    echo ""
    echo "To save the map when finished:"
    echo "  cd ~/ardu_ws"
    echo "  ./save_map.sh my_map_name"
    echo ""
fi

echo "========================================"

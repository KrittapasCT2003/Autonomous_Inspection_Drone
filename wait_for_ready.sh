#!/bin/bash
# Wait for Gazebo to be ready and spawn the drone

echo "=========================================="
echo "Waiting for Gazebo and Robot to be ready"
echo "=========================================="
echo ""

# Source ROS 2
source ~/ardu_ws/install/setup.bash

echo "Checking Gazebo..."
if ! pgrep -f "gz sim" > /dev/null; then
    echo "❌ Gazebo is not running!"
    echo "   Please run: ros2 launch ~/ardu_ws/iris_kmitl.launch.py"
    exit 1
fi
echo "✅ Gazebo is running"

echo ""
echo "Waiting for /odometry topic to become available..."
COUNTER=0
MAX_WAIT=60

while [ $COUNTER -lt $MAX_WAIT ]; do
    if timeout 1 ros2 topic echo /odometry --once >/dev/null 2>&1; then
        echo "✅ Odometry is publishing!"
        break
    fi
    
    echo -n "."
    sleep 1
    COUNTER=$((COUNTER + 1))
done

echo ""

if [ $COUNTER -eq $MAX_WAIT ]; then
    echo ""
    echo "❌ Timeout waiting for /odometry topic!"
    echo ""
    echo "Troubleshooting:"
    echo "1. Check if drone spawned in Gazebo (look for iris in the world)"
    echo "2. Check bridge is running: ros2 node list | grep bridge"
    echo "3. Check odometry topic exists: ros2 topic list | grep odometry"
    echo "4. Try restarting: Ctrl+C all terminals and start again"
    echo ""
    exit 1
fi

echo ""
echo "Checking all required topics..."

# Check scan
if timeout 2 ros2 topic hz /scan >/dev/null 2>&1; then
    echo "✅ /scan topic is active"
else
    echo "⚠️  /scan topic not publishing"
fi

# Check TF
if timeout 2 ros2 topic hz /tf >/dev/null 2>&1; then
    echo "✅ /tf topic is active"
else
    echo "⚠️  /tf topic not publishing"
fi

echo ""
echo "=========================================="
echo "System is READY!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. ARM the drone in MAVProxy:"
echo "     mode GUIDED"
echo "     arm throttle"
echo "     takeoff 2"
echo ""
echo "2. Move the drone to create map:"
echo "     python3 ~/ardu_ws/test_slam_movement.py"
echo ""
echo "3. Watch the map being created in RViz!"
echo ""

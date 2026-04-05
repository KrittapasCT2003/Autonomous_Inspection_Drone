#!/bin/bash
# Alternative: Run RViz2 directly without ROS 2 command wrapper
# This bypasses potential issues with ros2 run command

echo "=========================================="
echo "Testing RViz2 Wrapper"
echo "=========================================="
echo ""

# Source ROS 2  
source /opt/ros/humble/setup.bash
source ~/ardu_ws/install/setup.bash

echo "Launching RViz2 with SLAM config..."
echo ""

# Run wrapper directly
~/ardu_ws/rviz2_wrapper.sh -d ~/ardu_ws/slam_view.rviz

echo ""
echo "RViz2 closed."

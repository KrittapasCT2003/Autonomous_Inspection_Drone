#!/bin/bash
# Script to run SLAM Toolbox for Iris KMITL

echo "=========================================="
echo "Starting SLAM Toolbox for Iris KMITL"
echo "=========================================="
echo ""
echo "Make sure you have already run iris_kmitl.launch.py in another terminal!"
echo ""

# Source ROS 2
source ~/ardu_ws/install/setup.bash

# Run SLAM Toolbox
ros2 launch /home/chokun/ardu_ws/slam_toolbox.launch.py

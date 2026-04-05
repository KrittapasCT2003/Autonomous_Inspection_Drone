#!/bin/bash
# Script to launch RViz with SLAM visualization
# Fixes library conflicts by using correct environment

echo "Opening RViz for SLAM visualization..."
echo "You should see:"
echo "  - Map (occupancy grid)"
echo "  - LaserScan (red points)"
echo "  - Robot model"
echo ""

# Source ROS 2
source /opt/ros/humble/setup.bash
source ~/ardu_ws/install/setup.bash

# Use wrapper script to avoid library conflicts
~/ardu_ws/rviz2_wrapper.sh -d ~/ardu_ws/slam_view.rviz

echo "RViz closed."

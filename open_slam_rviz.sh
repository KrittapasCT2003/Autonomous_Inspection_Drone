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

# Fix library path issues
unset GTK_PATH
unset QT_PLUGIN_PATH
export QT_QPA_PLATFORM_PLUGIN_PATH=/opt/ros/humble/lib/qt-5/plugins

# Launch RViz with SLAM config
QT_QPA_PLATFORM=xcb ros2 run rviz2 rviz2 -d ~/ardu_ws/slam_view.rviz

echo "RViz closed."

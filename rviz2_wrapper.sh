#!/bin/bash
# Wrapper script for RViz2 to fix snap library conflicts

# Remove snap paths from LD_LIBRARY_PATH
export LD_LIBRARY_PATH=$(echo $LD_LIBRARY_PATH | tr ':' '\n' | grep -v '/snap/' | tr '\n' ':' | sed 's/:$//')

# Ensure ROS libraries are prioritized
export LD_LIBRARY_PATH=/opt/ros/humble/lib:/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH

# Remove problematic environment variables
unset GTK_PATH
unset QT_PLUGIN_PATH

# Set Qt plugin path
export QT_QPA_PLATFORM_PLUGIN_PATH=/opt/ros/humble/lib/qt-5/plugins
export QT_QPA_PLATFORM=xcb

# Run RViz2 with all arguments passed to this script
exec /opt/ros/humble/lib/rviz2/rviz2 "$@"

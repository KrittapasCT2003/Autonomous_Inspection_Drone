#!/bin/bash
# Script to save map using SLAM Toolbox

echo "=========================================="
echo "Saving Map from SLAM Toolbox"
echo "=========================================="
echo ""

# Default map name with timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
MAP_NAME="${1:-kmitl_map_$TIMESTAMP}"
MAP_DIR="/home/chokun/ardu_ws/maps"

# Create maps directory if it doesn't exist
mkdir -p "$MAP_DIR"

# Full path to map
MAP_PATH="$MAP_DIR/$MAP_NAME"

echo "Saving map to: $MAP_PATH"
echo ""

# Source ROS 2
source ~/ardu_ws/install/setup.bash

# Call the SLAM Toolbox save map service
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap "{name: {data: '$MAP_PATH'}}"

echo ""
echo "=========================================="
echo "Map saved successfully!"
echo "Files created:"
echo "  - $MAP_PATH.pgm (map image)"
echo "  - $MAP_PATH.yaml (map metadata)"
echo "  - $MAP_PATH.data (SLAM pose graph)"
echo "  - $MAP_PATH.posegraph (pose graph for continuing)"
echo "=========================================="

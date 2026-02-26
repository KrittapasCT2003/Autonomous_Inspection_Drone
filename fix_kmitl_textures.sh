#!/bin/bash
# Remove texture paths from .mtl file to stop warnings

cd /home/chokun/ardu_ws/install/kmitl_map/meshes

# Backup original file
cp KMITL_Zone_B.mtl KMITL_Zone_B.mtl.backup

# Remove all map_Ka and map_Kd lines (texture references)
sed -i '/^map_Ka.*C:\\/d' KMITL_Zone_B.mtl
sed -i '/^map_Kd.*C:\\/d' KMITL_Zone_B.mtl

echo "✅ Fixed KMITL_Zone_B.mtl - removed Windows texture paths"
echo "Backup saved as KMITL_Zone_B.mtl.backup"

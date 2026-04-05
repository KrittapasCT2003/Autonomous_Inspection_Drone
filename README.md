# ArduPilot ROS 2 Autonomous Drone Workspace

Autonomous drone simulation workspace using **ArduPilot SITL + Gazebo Harmonic + ROS 2 Humble** with SLAM mapping and Xbox joystick control.

> **โปรเจกต์จำลองโดรนอัตโนมัติ** ใช้ ArduPilot SITL + Gazebo Harmonic + ROS 2 Humble รองรับ SLAM mapping และควบคุมด้วยจอย Xbox

---

## Features / ความสามารถ

- **SITL Simulation** — ArduPilot Software-In-The-Loop with Gazebo Harmonic physics
- **KMITL World** — Custom 3D environment with dormitory building and solar panel models
- **SLAM Mapping** — Real-time 2D map building using SLAM Toolbox + LiDAR
- **Xbox Joystick Control** — Fly the drone manually with an Xbox 360/One controller
- **Odometry → TF Bridge** — Converts ArduPilot odometry to ROS TF for SLAM compatibility
- **RViz Visualization** — Pre-configured RViz views for SLAM and sensor data

---

## Tech Stack

| Component | Version |
|-----------|---------|
| ROS 2 | Humble |
| Gazebo | Harmonic |
| ArduPilot | SITL (Copter) |
| SLAM | slam_toolbox (async) |
| Bridge | ros_gz_bridge |
| DDS | Micro-XRCE-DDS |

---

## Project Structure / โครงสร้างโปรเจกต์

```
ardu_ws/
├── README.md
├── .gitignore
│
├── # === Launch Files (ROS 2 Launch) ===
├── iris_kmitl.launch.py          # Main: SITL + Gazebo KMITL world + LiDAR drone
├── iris_maze_lidar.launch.py     # Alternative: maze world with LiDAR
├── iris_maze_simple.launch.py    # Alternative: simple maze world
├── slam_toolbox.launch.py        # Launch SLAM Toolbox + odometry TF + RViz
├── xbox_joy_control.launch.py    # Launch Xbox joystick controller nodes
│
├── # === Python Nodes ===
├── xbox_drone_controller.py      # ROS 2 node: Xbox joy → /ap/cmd_vel
├── odometry_to_tf.py             # ROS 2 node: /odometry → TF (odom→base_link)
├── monitor.py                    # ROS 2 node: live drone status display
├── test_slam_movement.py         # Interactive drone flight for SLAM mapping
├── test_xbox_joy.py              # Debug: print joystick axis/button values
│
├── # === Configuration ===
├── slam_toolbox_config.yaml      # SLAM Toolbox parameters
├── xbox_joy_config.yaml          # Joystick axis/button mapping
├── iris_maze_bridge.yaml         # ros_gz_bridge topic config (3D LiDAR)
├── iris_maze_2d_bridge.yaml      # ros_gz_bridge topic config (2D LiDAR)
├── mav.parm / mav_0_1.parm      # ArduPilot parameters
├── slam_view.rviz                # RViz config for SLAM visualization
│
├── # === Shell Scripts ===
├── run_slam_toolbox.sh           # Quick-start SLAM Toolbox
├── run_xbox_joy.sh               # Quick-start Xbox controller
├── open_slam_rviz.sh             # Open RViz with SLAM config
├── save_map.sh                   # Save SLAM map to maps/
├── check_slam_status.sh          # Diagnostic: check SLAM health
├── wait_for_ready.sh             # Wait for Gazebo + odometry ready
├── rviz2_wrapper.sh              # Fix snap/Qt library conflicts for RViz
├── setup_velocity_control.sh     # MAVProxy velocity control commands
├── test_velocity_mavproxy.sh     # MAVProxy velocity cheat-sheet
├── fix_kmitl_textures.sh         # Fix Windows paths in KMITL mesh files
├── install_gazebo.sh             # Install Gazebo + ROS-Gz + ArduPilot plugin
├── test_rviz.sh                  # Test RViz launch
│
├── # === Documentation ===
├── docs/
│   ├── SLAM_TOOLBOX_GUIDE.md     # SLAM Toolbox setup & usage guide
│   ├── XBOX_JOY_GUIDE.md         # Xbox controller setup & usage guide
│   ├── XBOX_JOY_STEPS.txt        # Quick steps for Xbox control
│   ├── MAVPROXY_GUIDE.md         # MAVProxy commands reference
│   ├── HOW_TO_OPEN_RVIZ.md       # RViz troubleshooting
│   ├── RVIZ_GUIDE.md             # RViz usage guide
│   ├── FIX_MAP_NOT_SHOWING.md    # Fix: SLAM map not displaying
│   └── FIX_ODOMETRY_PROBLEM.md   # Fix: odometry/TF issues
│
├── # === Gazebo Models ===
├── .gz_d/sim/models/             # Custom Gazebo models
│   ├── Domitory_Map_KMITL/       # KMITL dormitory 3D mesh
│   ├── Solar_Panel/              # Solar panel mesh
│   ├── Clean_Solar/              # Normal solar panel texture
│   ├── Crack_Solar/              # Cracked solar panel texture
│   ├── Dirty_Solar/              # Dirty solar panel texture
│   └── iris_with_ardupilot/      # Iris drone model config
│
├── # === ROS 2 Source Packages (submodules) ===
├── src/
│   ├── ardupilot/                # ArduPilot source
│   ├── ardupilot_gazebo/         # ArduPilot Gazebo plugin
│   ├── ardupilot_gz/             # ArduPilot-Gazebo integration
│   ├── ardupilot_ros/            # ArduPilot ROS 2 interface
│   ├── ardupilot_sitl_models/    # SITL model definitions
│   ├── ros_gz/                   # ROS-Gazebo bridge
│   ├── micro_ros_agent/          # Micro-XRCE-DDS agent
│   └── sdformat_urdf/            # SDF to URDF converter
│
├── # === Generated (gitignored) ===
├── build/                        # colcon build output
├── install/                      # colcon install output
├── log/                          # colcon log output
├── logs/                         # ArduPilot binary logs
├── maps/                         # Saved SLAM maps
└── terrain/                      # Terrain data cache
```

---

## Prerequisites / สิ่งที่ต้องติดตั้งก่อน

- **Ubuntu 22.04** (Jammy)
- **ROS 2 Humble** — [Install Guide](https://docs.ros.org/en/humble/Installation.html)
- **Gazebo Harmonic** — installed via `install_gazebo.sh`
- **ArduPilot SITL** — built from `src/ardupilot/`
- **slam_toolbox** — `sudo apt install ros-humble-slam-toolbox`
- **Xbox 360/One controller** (optional, for manual flight)

---

## Quick Start / เริ่มต้นใช้งาน

### 1. Build the workspace / บิลด์

```bash
cd ~/ardu_ws
source /opt/ros/humble/setup.bash
colcon build --packages-up-to ardupilot_gz_bringup ardupilot_sitl
source install/setup.bash
```

### 2. Launch simulation / เปิดจำลอง

```bash
# Terminal 1: Start SITL + Gazebo + KMITL world
ros2 launch ~/ardu_ws/iris_kmitl.launch.py
```

### 3. Start SLAM mapping / เริ่ม SLAM

```bash
# Terminal 2: Launch SLAM Toolbox + RViz
./run_slam_toolbox.sh
# or
ros2 launch ~/ardu_ws/slam_toolbox.launch.py
```

### 4. Fly & map / บินสร้างแผนที่

**Option A — Xbox Controller:**
```bash
# Terminal 3: Start Xbox joystick control
./run_xbox_joy.sh
```

**Option B — Automated test flight:**
```bash
# Terminal 3: Run automated exploration
python3 test_slam_movement.py
```

### 5. Save map / บันทึกแผนที่

```bash
./save_map.sh
```

---

## Key ROS 2 Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/ap/cmd_vel` | `geometry_msgs/Twist` | Velocity commands to drone |
| `/scan` | `sensor_msgs/LaserScan` | 2D LiDAR scan data |
| `/odometry` | `nav_msgs/Odometry` | Drone odometry from ArduPilot |
| `/map` | `nav_msgs/OccupancyGrid` | SLAM-generated map |
| `/joy` | `sensor_msgs/Joy` | Xbox controller input |

---

## Troubleshooting / แก้ปัญหา

See guides in `docs/`:
- **Map not showing in RViz** → `docs/FIX_MAP_NOT_SHOWING.md`
- **Odometry/TF problems** → `docs/FIX_ODOMETRY_PROBLEM.md`
- **SLAM Toolbox setup** → `docs/SLAM_TOOLBOX_GUIDE.md`
- **RViz won't open** → `docs/HOW_TO_OPEN_RVIZ.md`

### Quick diagnostic / ตรวจสอบเร็ว  
```bash
./check_slam_status.sh
```

---

## License

This project is for educational and research purposes.

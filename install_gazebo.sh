#!/bin/bash
# สคริปต์ติดตั้ง Gazebo สำหรับ ArduPilot + ROS2 Humble

set -e  # หยุดถ้าเจอ error

echo "=== ติดตั้ง Gazebo Harmonic + ROS2 Integration ==="

# 1. ติดตั้ง Gazebo Harmonic (LTS สำหรับ ROS2 Humble)
echo "1. ติดตั้ง Gazebo Harmonic..."
sudo apt-get update
sudo apt-get install -y \
  curl \
  lsb-release \
  gnupg

# เพิ่ม Gazebo repository (ตามเอกสารอย่างเป็นทางการ)
sudo curl https://packages.osrfoundation.org/gazebo.gpg --output /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] https://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/gazebo-stable.list > /dev/null

sudo apt-get update
sudo apt-get install -y gz-harmonic

# 2. ติดตั้ง ROS2-Gazebo Harmonic bridge (ใช้แค่ชุด gzharmonic)
echo "2. ติดตั้ง ROS2-Gazebo Harmonic packages..."
sudo apt install -y \
  ros-humble-ros-gzharmonic

# 3. ติดตั้ง dependencies สำหรับ ArduPilot plugin
echo "3. ติดตั้ง dependencies..."
sudo apt install -y \
  libgz-sim8-dev \
  rapidjson-dev \
  cmake \
  build-essential

# 4. Clone และ build ArduPilot Gazebo plugin
echo "4. Build ArduPilot Gazebo plugin..."
cd ~/ardu_ws/src/

if [ ! -d "ardupilot_gazebo" ]; then
  git clone https://github.com/ArduPilot/ardupilot_gazebo
fi

cd ardupilot_gazebo
mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make -j$(nproc)
sudo make install

echo ""
echo "=== ติดตั้งเสร็จสิ้น! ==="
echo ""
echo "ขั้นตอนต่อไป:"
echo "1. source ~/.bashrc"
echo "2. ทดสอบรัน: gz sim -v4 -r iris_runway.sdf"
echo "3. ตรวจสอบเวอร์ชัน: gz sim --version"
echo "4. รัน SITL กับ Gazebo: sim_vehicle.py -v ArduCopter -f gazebo-iris --console --map"
echo ""
echo "Note: Gazebo Harmonic ใช้คำสั่ง 'gz' แทน 'gazebo'"
echo ""

# วิธีใช้งาน SLAM Toolbox กับ Iris KMITL

## ขั้นตอนการทำ SLAM และบันทึก Map

⚠️ **สำคัญ:** ต้องรัน Gazebo ใหม่หลังจากแก้ไข launch file!

### 1. เปิด Terminal 1: รัน Gazebo + SITL + Drone
```bash
cd ~/ardu_ws
ros2 launch ~/ardu_ws/iris_kmitl.launch.py
```

**สิ่งที่จะเกิดขึ้น:**
- Gazebo จะเปิดขึ้นมาพร้อม KMITL world
- Drone Iris จะ spawn พร้อม LiDAR sensor
- ArduPilot SITL จะเริ่มทำงาน
- RViz จะเปิดขึ้นมาแสดง LiDAR data
- **Odometry จาก Gazebo จะถูก publish เป็น TF**

---

### 2. เปิด Terminal 2: รัน MicroXRCE-DDS Agent
```bash
cd ~/ardu_ws
MicroXRCEAgent udp4 -p 2019
```

**หมายเหตุ:** ถ้า iris_kmitl.launch.py รัน agent ให้แล้ว ไม่ต้องรันขั้นตอนนี้

---

### 3. เปิด Terminal 3: รัน SLAM Toolbox
```bash
ros2 launch ~/ardu_ws/slam_toolbox.launch.py
```

**สิ่งที่จะเกิดขึ้น:**
- Odometry to TF converter จะ convert /odometry -> TF (odom -> base_link)
- SLAM Toolbox จะเริ่มรอ scan data
- RViz จะเปิดขึ้น (ถ้าเปิด Gazebo ไว้แล้ว อาจต้องปิด RViz ของ Gazebo)
- **แต่ map ยังไม่ปรากฏ จนกว่า drone จะเคลื่อนที่!**

---

### 4. ควบคุม Drone เพื่อสร้าง Map

**ตัวเลือกที่ 1: ใช้ MAVProxy**
```bash
mavproxy.py --master=tcp:127.0.0.1:5760
```
จากนั้นพิมพ์คำสั่ง:
```
mode GUIDED
arm throttle
takeoff 2
```

**ตัวเลือกที่ 2: ใช้ ROS 2 Topic**
```bash
# บินขึ้น
ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0, y: 0, z: 1}}" --once

# เคลื่อนที่ไปข้างหน้า
ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 1, y: 0, z: 0}}" --once

# หมุนซ้าย/ขวา
ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.5}}" --once
```

**เคล็ดลับ:**
- บินช้าๆ และมีการ overlap ของพื้นที่ที่สแกน
- ให้ drone เคลื่อนที่ครบทุกมุมของ environment
- ดู RViz เพื่อดูว่า map สร้างครบหรือยัง

---

### 5. บันทึก Map

**เมื่อสร้าง map เสร็จแล้ว:**

**วิธีที่ 1: ใช้ script (แนะนำ)**
```bash
# บันทึกแบบใช้ชื่อพร้อม timestamp
cd ~/ardu_ws
./save_map.sh

# หรือกำหนดชื่อ map เอง
./save_map.sh my_kmitl_map
```

**วิธีที่ 2: ใช้ ROS 2 service โดยตรง**
```bash
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap "{name: {data: '/home/chokun/ardu_ws/maps/my_map'}}"
```

---

### 6. ดูไฟล์ Map ที่บันทึก

```bash
ls -lh ~/ardu_ws/maps/
```

**ไฟล์ที่จะได้:**
- `*.pgm` - รูปภาพของ map
- `*.yaml` - metadata ของ map (resolution, origin, etc.)
- `*.data` - SLAM pose graph data
- `*.posegraph` - ใช้สำหรับ continue mapping ในครั้งต่อไป

---

## ตรวจสอบระบบ

### ตรวจสอบ Topics
```bash
# ดู topics ทั้งหมด
ros2 topic list

# ตรวจสอบ LiDAR data
ros2 topic echo /scan

# ตรวจสอบ map
ros2 topic echo /map
```

### ตรวจสอบ TF Tree
```bash
ros2 run tf2_tools view_frames
evince frames.pdf
```

### ตรวจสอบ SLAM Toolbox status
```bash
ros2 topic echo /slam_toolbox/feedback
```

---

## การใช้ Map ที่บันทึกไว้

### เปลี่ยนโหมดจาก Mapping เป็น Localization

แก้ไขไฟล์ `slam_toolbox_config.yaml`:
```yaml
mode: localization  # เปลี่ยนจาก mapping เป็น localization
map_file_name: /home/chokun/ardu_ws/maps/my_kmitl_map
```

จากนั้นรัน SLAM Toolbox อีกครั้ง - มันจะใช้ map ที่มีอยู่แล้วแทนการสร้างใหม่

---

## Troubleshooting

### ไม่มี /scan topic
```bash
# ตรวจสอบว่า Gazebo และ bridge ทำงานหรือไม่
ros2 topic list | grep scan
```

### Map ไม่ update
- ตรวจสอบว่า drone กำลังเคลื่อนที่อยู่
- ตรวจสอบว่า LiDAR มีข้อมูล: `ros2 topic hz /scan`
- ตรวจสอบ TF: ต้องมี map -> odom -> base_link -> base_scan

### SLAM Toolbox error
```bash
# ลอง restart SLAM Toolbox
# Ctrl+C ใน terminal ที่รัน SLAM
# จากนั้นรันใหม่
./run_slam_toolbox.sh
```

---

## พารามิเตอร์สำคัญใน Config

แก้ไขได้ที่ `slam_toolbox_config.yaml`:

- `resolution: 0.05` - ความละเอียดของ map (เมตร/pixel)
- `max_laser_range: 10.0` - ระยะไกลสุดของ LiDAR (เมตร)
- `minimum_travel_distance: 0.5` - ระยะทางขั้นต่ำก่อน update map (เมตร)
- `do_loop_closing: true` - เปิดใช้งาน loop closure (ลดการเลื่อนไหล)

---

**เอกสารนี้สร้างโดย GitHub Copilot**  
วันที่: February 26, 2026

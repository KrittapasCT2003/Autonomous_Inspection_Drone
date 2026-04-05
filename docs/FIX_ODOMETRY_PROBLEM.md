# 🚨 แก้ปัญหา: Map ไม่ปรากฏ - Odometry ไม่มีข้อมูล

## ปัญหาที่พบ:

```
❌ /odometry topic ไม่มีข้อมูล
❌ TF transforms ไม่มีเลย (map->odom->base_link->base_scan)
❌ Map ว่างเปล่า (width: 0, height: 0)
```

## สาเหตุ:

**Drone ยังไม่ได้ spawn ใน Gazebo หรือ spawn ไม่สำเร็จ!**

- Gazebo เปิดอยู่ ✅
- SLAM Toolbox รันอยู่ ✅
- `/scan` มีข้อมูล ✅
- แต่ **`/odometry` ไม่มีข้อมูล** ❌

---

## วิธีแก้ (ทำตามลำดับ):

### ขั้นตอนที่ 1: ยกเลิกทุกอย่างที่รันอยู่

**กด Ctrl+C ใน Terminals ทั้งหมด:**
- Terminal ที่รัน `iris_kmitl.launch.py`
- Terminal ที่รัน `slam_toolbox.launch.py`  
- Terminal ที่รัน MAVProxy
- Terminal ที่รัน RViz

---

### ขั้นตอนที่ 2: เปิดระบบใหม่ทั้งหมด (ตามลำดับ)

#### **Terminal 1: Gazebo + Drone + SITL**
```bash
cd ~/ardu_ws
ros2 launch ~/ardu_ws/iris_kmitl.launch.py
```

**รอให้เห็น:**
- `[gz_sim_server-1] Loaded level`
- `[spawn_robot-...]` หรือ `Spawn: true`
- **ดูใน Gazebo ว่ามี drone (iris) หรือไม่**

**รอประมาณ 10-15 วินาที** ให้ Gazebo load เสร็จและ spawn drone

---

#### **Terminal 2: ตรวจสอบว่าระบบพร้อม**
```bash
cd ~/ardu_ws
./wait_for_ready.sh
```

**ถ้าได้:**
```
✅ Gazebo is running
✅ Odometry is publishing!
✅ /scan topic is active  
✅ /tf topic is active
System is READY!
```

→ **ข้ามไปขั้นตอนที่ 3**

**ถ้าได้:**
```
❌ Timeout waiting for /odometry topic!
```

→ **ปัญหา: Drone ไม่ได้ spawn!**

**วิธีแก้:**
1. ดูใน Gazebo window - มี drone อยู่ไหม?
2. ถ้าไม่มี → Ctrl+C Terminal 1 และรันใหม่
3. ถ้ามี → อาจต้องรอนานขึ้น หรือ bridge ไม่ทำงาน

---

#### **Terminal 3: SLAM Toolbox + RViz**
```bash
cd ~/ardu_ws
ros2 launch ~/ardu_ws/slam_toolbox.launch.py
```

**รอให้เห็น:**
- `[odometry_to_tf-...] Odometry to TF node started`
- `[odometry_to_tf-...] Publishing TF: odom -> base_link`
- `[slam_toolbox-...] Adding node to graph`
- RViz เปิดขึ้นมา

---

#### **Terminal 4: ตรวจสอบสถานะอีกครั้ง**
```bash
cd ~/ardu_ws
./check_slam_status.sh
```

**ควรได้:**
```
✅ SLAM Toolbox is running
✅ /scan topic active
✅ map -> odom transform exists
✅ odom -> base_link transform exists
✅ base_link -> base_scan transform exists
⚠️ Map is empty - drone needs to move!
```

---

#### **Terminal 5: ARM และบิน**
```bash
mavproxy.py --master=tcp:127.0.0.1:5760

# ใน MAVProxy:
mode GUIDED
arm throttle  
takeoff 2
```

รอ 10-15 วินาที ให้ขึ้นถึง 2m

---

#### **Terminal 6: เคลื่อนที่ Drone**
```bash
cd ~/ardu_ws
python3 test_slam_movement.py

# กด ENTER เมื่อ drone พร้อม
# เลือก 1 (Square pattern)
```

---

### ขั้นตอนที่ 3: ดู Map ใน RViz

เมื่อ drone เริ่มเคลื่อนที่:
- ⬜ **สีขาว** = พื้นที่ว่าง (free space)
- ⬛ **สีดำ** = สิ่งกีดขวาง (obstacles)
- 🔳 **สีเทา** = ยังไม่ทราบ (unknown)

Map จะค่อยๆ ปรากฏขึ้น!

---

## 🔍 Troubleshooting:

### ปัญหา: `/odometry` ยังไม่มีข้อมูล

**วิธีเช็ค:**
```bash
ros2 topic list | grep odometry
ros2 topic info /odometry
timeout 2 ros2 topic echo /odometry --once
```

**ถ้า timeout:**
- Drone ไม่ได้ spawn ใน Gazebo
- Bridge ไม่ทำงาน
- Gazebo odometry plugin ไม่ทำงาน

**วิธีแก้:**
1. **ดู Gazebo GUI** - มี drone หรือไม่?
2. **เช็ค bridge:**
   ```bash
   ros2 node list | grep bridge
   ros2 node info /ros_gz_bridge
   ```
3. **รีสตาร์ททั้งหมดใหม่**

---

### ปัญหา: Drone spawn ไม่สำเร็จ

**อาการ:**
- Gazebo เปิดแต่ไม่เห็น drone
- `/odometry` topic ไม่มี

**วิธีแก้:**
```bash
# Kill ทุกอย่าง
pkill -f "gz sim"
pkill -f "arducopter"
pkill -f "ros2 launch"

# รันใหม่
ros2 launch ~/ardu_ws/iris_kmitl.launch.py
```

---

### ปัญหา: TF transforms ยังไม่มี

**เช็คว่า odometry_to_tf ทำงานไหม:**
```bash
ros2 node list | grep odometry
ros2 node info /odometry_to_tf
ros2 topic hz /tf
```

**ถ้า /tf ไม่มีข้อมูล:**
- `/odometry` ไม่มีข้อมูล (ดูข้างบน)
- `odometry_to_tf` node ไม่ทำงาน (รีสตาร์ท slam_toolbox.launch.py)

---

## 📝 สรุป:

**ปัญหาหลัก:** `/odometry` topic ไม่มีข้อมูล → TF ไม่มี → Map ไม่ปรากฏ

**วิธีแก้:**
1. ✅ รีสตาร์ททุกอย่างใหม่
2. ✅ รอให้ Gazebo spawn drone สำเร็จ (10-15 วินาที)
3. ✅ รัน `./wait_for_ready.sh` เพื่อเช็ค
4. ✅ เมื่อระบบพร้อม จึงรัน SLAM
5. ✅ ARM + บิน + เคลื่อนที่
6. ✅ ดู map ปรากฏใน RViz!

---

**Last updated:** February 26, 2026

# 🗺️ วิธีแก้ปัญหา Map ไม่ขึ้นใน RViz

## ปัญหา: Map Status Error ใน RViz

### สาเหตุหลัก:
1. **Drone ยังไม่ได้เคลื่อนที่** - SLAM ต้องการการเคลื่อนที่เพื่อสร้าง map
2. **Map ยังว่างเปล่า** - width: 0, height: 0, data: []
3. **ต้อง ARM และบินขึ้นก่อน**

---

## ✅ วิธีแก้ (ทำตามลำดับ):

### **ขั้นตอนที่ 1: เปิดระบบ**

**Terminal 1: Gazebo + Drone**
```bash
ros2 launch ~/ardu_ws/iris_kmitl.launch.py
```

**Terminal 2: SLAM Toolbox + RViz**
```bash
ros2 launch ~/ardu_ws/slam_toolbox.launch.py
```

---

### **ขั้นตอนที่ 2: ARM และบินขึ้น**

**Terminal 3: MAVProxy**
```bash
mavproxy.py --master=tcp:127.0.0.1:5760
```

**ใน MAVProxy พิมพ์:**
```
mode GUIDED
arm throttle
takeoff 2
```

รอให้ drone บินขึ้นถึง 2 เมตร (ประมาณ 10-15 วินาที)

---

### **ขั้นตอนที่ 3: เคลื่อนที่ Drone เพื่อสร้าง Map**

**วิธีที่ 1: ใช้ Test Script (แนะนำ)** ⭐

**Terminal 4:**
```bash
cd ~/ardu_ws
python3 test_slam_movement.py
```

เลือก pattern:
- **1 = Square pattern** - เคลื่อนที่เป็นสี่เหลี่ยม (ง่าย, แนะนำ)
- **2 = Exploration pattern** - สำรวจครอบคลุม
- **3 = Manual control** - ควบคุมเองด้วย keyboard

**วิธีที่ 2: ควบคุมด้วย ROS 2 Topics**

```bash
# เดินหน้า 3 วินาที
ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5, y: 0, z: 0}}" --once
sleep 3

# หมุนซ้าย
ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist "{angular: {z: 0.3}}" --once
sleep 2

# หยุด
ros2 topic pub /ap/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0, y: 0, z: 0}}" --once
```

**วิธีที่ 3: ใช้ MAVProxy**
```
# ใน MAVProxy
velocity 5 0 0  # เดินหน้า
velocity 0 5 0  # เดินซ้าย
velocity 0 -5 0 # เดินขวา
velocity 0 0 0  # หยุด
```

---

### **ขั้นตอนที่ 4: ตรวจสอบ Map ใน RViz**

เมื่อ drone เริ่มเคลื่อนที่ คุณจะเห็น:
1. **Map (สีเทา/ขาว/ดำ)** ค่อยๆ ปรากฏขึ้น
   - ⬜ สีขาว = พื้นที่ว่าง (free space)
   - ⬛ สีดำ = สิ่งกีดขวาง (obstacles)
   - 🔳 สีเทา = ยังไม่รู้ข้อมูล (unknown)

2. **LaserScan (แท่งสีขาว)** - LiDAR กำลังสแกน

3. **Robot Model** - ตัว drone เคลื่อนที่

4. **TF Frames** - แกน coordinate frames

---

## 🔍 การตรวจสอบว่าทำงานหรือไม่:

### **ตรวจสอบว่า Map กำลังสร้าง:**
```bash
source ~/ardu_ws/install/setup.bash
ros2 topic echo /map --once
```

**ถ้าทำงานดี จะเห็น:**
```yaml
width: 100    # หรือมากกว่า 0
height: 100   # หรือมากกว่า 0
data: [0, 0, -1, 100, ...]  # มีข้อมูล
```

### **ตรวจสอบว่า SLAM กำลังทำงาน:**
```bash
ros2 topic echo /slam_toolbox/feedback
```

### **ตรวจสอบ Scan:**
```bash
ros2 topic hz /scan
# ควรได้ประมาณ 9-10 Hz
```

### **ตรวจสอบ Transform:**
```bash
ros2 run tf2_ros tf2_echo map base_link
# ควรเห็นค่า translation และ rotation เปลี่ยนไปเมื่อ drone เคลื่อนที่
```

---

## 💾 บันทึก Map:

เมื่อสร้าง map เสร็จแล้ว:
```bash
cd ~/ardu_ws
./save_map.sh my_drone_map
```

Map จะถูกบันทึกที่ `~/ardu_ws/maps/my_drone_map.*`

---

## ⚠️ Troubleshooting:

### **ปัญหา: Map ยังไม่ขึ้น (width: 0, height: 0)**
**วิธีแก้:**
- ✅ ตรวจสอบว่า drone **บินขึ้นแล้ว** (ไม่ใช่อยู่บนพื้น)
- ✅ **เคลื่อนที่ drone** อย่างน้อย 0.5-1 เมตร
- ✅ รัน `python3 test_slam_movement.py` เพื่อเคลื่อนที่อัตโนมัติ

### **ปัญหา: Map Status Error ใน RViz**
**วิธีแก้:**
```bash
# ใน RViz:
# 1. คลิกที่ Display "Map"
# 2. ตรวจสอบ Topic = /map
# 3. ตรวจสอบ Fixed Frame = map
# 4. ถ้ายัง error ให้ลบ Map display และเพิ่มใหม่
```

### **ปัญหา: Transform Error "Could not transform from [] to [map]"**
**วิธีแก้:**
- RM และ rebuild workspace ใหม่
- Restart SLAM Toolbox

```bash
# Kill SLAM
# จากนั้นรันใหม่
ros2 launch ~/ardu_ws/slam_toolbox.launch.py
```

### **ปัญหา: Drone ไม่เคลื่อนที่**
**วิธีแก้:**
- ตรวจสอบว่า ARM แล้ว: `arm throttle` ใน MAVProxy
- ตรวจสอบ mode: `mode GUIDED`
- ตรวจสอบ altitude: `takeoff 2`

---

## 📊 เคล็ดลับการสร้าง Map ที่ดี:

1. **บินช้าๆ** - ความเร็วไม่เกิน 0.5-1 m/s
2. **บินเป็นรูปแบบ** - square, zigzag, exploration pattern
3. **มี overlap** - เคลื่อนที่ให้แต่ละพื้นที่ซ้ำซ้อนกันบ้าง
4. **หมุนรอบตัว** - หมุน 360° เพื่อสแกนรอบทิศทาง
5. **บินที่ความสูงคงที่** - อย่าเปลี่ยนความสูงบ่อย (2D SLAM)

---

## 🎯 สรุป:

**สาเหตุที่ Map ไม่ขึ้นสีขาว:**
- Drone ยังไม่ได้เคลื่อนที่!

**วิธีแก้:**
1. ARM + Takeoff
2. รัน `python3 test_slam_movement.py`
3. เลือก pattern 1 (Square)
4. รอดู map สร้างใน RViz

**หลังจากนั้น:**
- Map จะค่อยๆ ปรากฏเป็นสีขาว/ดำ/เทา
- เคลื่อนที่ครบรอบพื้นที่
- บันทึก map ด้วย `./save_map.sh`

---

**Last updated:** February 26, 2026

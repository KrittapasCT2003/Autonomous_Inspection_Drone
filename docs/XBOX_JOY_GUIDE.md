# 🎮 การควบคุมโดรนด้วย Xbox 360 Joystick

คู่มือการตั้งค่าและใช้งานจอย Xbox 360 pad (045e-028e) เพื่อควบคุมโดรน ArduPilot

---

## 📋 สิ่งที่ต้องเตรียม

### 1. ติดตั้ง ROS2 Joy Package

```bash
sudo apt update
sudo apt install ros-humble-joy joystick
```

### 2. ตรวจสอบจอยสติ๊ก

เสียบจอย Xbox 360 แล้วตรวจสอบ:

```bash
# ดูว่าระบบรู้จักจอยหรือไม่
ls -la /dev/input/js*

# ควรเห็น: /dev/input/js0
```

### 3. ทดสอบจอยสติ๊ก

```bash
# ทดสอบการทำงานของจอย
jstest /dev/input/js0

# หรือดูข้อมูล
jstest --normal /dev/input/js0
```

กด Ctrl+C เพื่อออก

---

## 🚀 วิธีใช้งาน

### วิธีที่ 1: ใช้สคริปต์ (แนะนำ)

```bash
# ให้สิทธิ์รัน
chmod +x ~/ardu_ws/run_xbox_joy.sh

# รัน
./run_xbox_joy.sh
```

### วิธีที่ 2: รันด้วย Launch File

```bash
cd ~/ardu_ws
source install/setup.bash
ros2 launch ~/ardu_ws/xbox_joy_control.launch.py
```

### วิธีที่ 3: รันแยกทีละขั้นตอน

**Terminal 1: Joy Node**
```bash
source ~/ardu_ws/install/setup.bash
ros2 run joy joy_node
```

**Terminal 2: Xbox Controller**
```bash
source ~/ardu_ws/install/setup.bash
python3 ~/ardu_ws/xbox_drone_controller.py
```

---

## 🎮 การควบคุม

### Left Stick (ซ้าย)
- **← →** : Roll - บินไปซ้าย/ขวา
- **↑ ↓** : Pitch - บินไปหน้า/หลัง

### Right Stick (ขวา)
- **← →** : Yaw - หมุนซ้าย/ขวา
- **↑ ↓** : Throttle - ความสูงขึ้น/ลง

### Buttons (ปุ่ม)
- **🅰️  A** : Arm/Disarm มอเตอร์
- **🅱️  B** : สลับโหมด GUIDED ↔️ LOITER
- **❎ X** : RTL (Return to Launch - กลับบ้าน)
- **🅼️  Y** : LAND (ลงจอด)

---

## 📝 ขั้นตอนการบินแบบสมบูรณ์

### 1. เริ่มต้นระบบ

**Terminal 1: Gazebo + SITL**
```bash
cd ~/ardu_ws
source install/setup.bash
ros2 launch ~/ardu_ws/iris_kmitl.launch.py
```

**Terminal 2: Xbox Controller**
```bash
cd ~/ardu_ws
./run_xbox_joy.sh
```

**Terminal 3: MAVProxy (สำหรับ takeoff)**
```bash
mavproxy.py --master=tcp:127.0.0.1:5760 --console
```

### 2. เตรียมบิน

ใน MAVProxy:
```bash
param set ARMING_CHECK 0
mode GUIDED
arm throttle
takeoff 3
```

### 3. ควบคุมด้วยจอย

เมื่อโดรนขึ้นไปแล้ว (สูงประมาณ 3m):

1. **ใช้ Right Stick ↑↓** ควบคุมความสูง
2. **ใช้ Left Stick** เคลื่อนที่ไปรอบๆ
3. **Right Stick ←→** หมุนขวา/ซ้าย

### 4. ลงจอด

**วิธีที่ 1:** กดปุ่ม **Y** บนจอย → LAND

**วิธีที่ 2:** กดปุ่ม **X** บนจอย → RTL (กลับบ้านแล้วลงจอด)

**วิธีที่ 3:** ใน MAVProxy พิมพ์ `land` หรือ `rtl`

---

## ⚙️ การปรับแต่ง

### ปรับความเร็ว

แก้ไขไฟล์ [xbox_drone_controller.py](xbox_drone_controller.py) บรรทัดที่ 38-39:

```python
self.max_linear_speed = 2.0  # ความเร็วเคลื่อนที่ (m/s)
self.max_angular_speed = 1.0  # ความเร็วหมุน (rad/s)
```

### ปรับ Deadzone

บรรทัดที่ 40:

```python
self.deadzone = 0.1  # ช่วง deadzone (0.0-1.0)
```

### เปลี่ยนการ Map ปุ่ม

แก้ไขบรรทัด 89-104 ในฟังก์ชัน `joy_callback()`

---

## 🐛 แก้ปัญหา

### ❌ ไม่พบจอย (/dev/input/js0 ไม่มี)

```bash
# 1. ตรวจสอบว่าเสียบแล้วหรือยัง
lsusb | grep Xbox

# ควรเห็น: Microsoft Corp. Xbox360 Controller

# 2. โหลด kernel module
sudo modprobe xpad

# 3. ตรวจสอบอีกครั้ง
ls -la /dev/input/js*
```

### ❌ joy_node ไม่ทำงาน

```bash
# ติดตั้ง joy package
sudo apt install ros-humble-joy

# ตรวจสอบว่าติดตั้งแล้ว
ros2 pkg list | grep joy
```

### ❌ โดรนไม่เคลื่อนที่ตามจอย

1. ตรวจสอบว่าโดรนอยู่ใน **GUIDED mode**:
   ```bash
   # ใน MAVProxy
   mode GUIDED
   ```

2. ตรวจสอบว่า joy topic ทำงาน:
   ```bash
   ros2 topic echo /joy
   # ลอง กดปุ่มในจอย ควรเห็นค่าเปลี่ยน
   ```

3. ตรวจสอบว่า cmd_vel ทำงาน:
   ```bash
   ros2 topic echo /ap/cmd_vel
   # ควบคุมจอย ควรเห็นค่าเปลี่ยน
   ```

### ❌ จอยไช้งานได้แต่โดรนไม่ตอบสนอง

ตรวจสอบ parameters ใน ArduPilot:

```bash
# ใน MAVProxy
param show GUIDED_OPTIONS
# ต้องรองรับ velocity control

# ถ้าไม่ได้ผล ลองเปลี่ยนไปใช้ setpoint แทน cmd_vel
```

---

## 📊 ตรวจสอบการทำงาน

### ดู Joy Topics

```bash
# ดู topics ทั้งหมด
ros2 topic list | grep joy

# ดูข้อมูลจอยแบบเรียลไทม์
ros2 topic echo /joy

# ดูความถี่
ros2 topic hz /joy
# ควรได้ประมาณ 20 Hz
```

### ดูคำสั่งที่ส่งไปโดรน

```bash
ros2 topic echo /ap/cmd_vel
```

### ทดสอบการ Map ปุ่ม

```bash
# รัน node แล้วกดปุ่มต่างๆ ดูว่า log แสดงอะไร
ros2 run joy joy_node --ros-args --log-level debug
```

---

## 📚 อ้างอิง

- [ROS2 Joy Package](http://wiki.ros.org/joy)
- [ArduPilot GUIDED Mode](https://ardupilot.org/copter/docs/ac2_guidedmode.html)
- [Xbox 360 Controller Linux](https://github.com/paroj/xpad)

---

## ✅ Checklist การใช้งาน

- [ ] ติดตั้ง `ros-humble-joy` และ `joystick` แล้ว
- [ ] เสียบจอย Xbox 360 และตรวจสอบ `/dev/input/js0` แล้ว
- [ ] ทดสอบจอยด้วย `jstest` ทำงานปกติ
- [ ] รัน Gazebo + SITL แล้ว
- [ ] รัน Xbox controller แล้ว (`./run_xbox_joy.sh`)
- [ ] Takeoff โดรนด้วย MAVProxy แล้ว
- [ ] โดรนอยู่ใน GUIDED mode
- [ ] ทดสอบควบคุมด้วยจอย ทำงานได้

---

🎉 **ขอให้สนุกกับการบินโดรน!**

หากมีปัญหา สามารถเปิด issue หรือติดต่อได้เลย

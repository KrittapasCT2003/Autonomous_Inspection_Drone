## 🚁 คู่มือบินโดรนใน SITL ด้วย MAVProxy

### ⚠️ ปัญหาที่พบ: "โดรนไม่เข้า GUIDED mode"

**สาเหตุที่เป็นไปได้:**
1. Pre-arm checks ไม่ผ่าน
2. EKF ยังไม่พร้อม (กำลังเริ่มต้น)
3. GPS lock ไม่ได้ (ถ้าต้องใช้ GPS)
4. คำสั่งซ้ำซ้อน (พิมพ์เร็วเกินไป)

---

## ✅ วิธีแก้ปัญหา - ทีละขั้นตอน

### **ขั้นที่ 1: เชื่อมต่อ MAVProxy**
```bash
mavproxy.py --master=tcp:127.0.0.1:5760 --console
```

รอจนเห็น:
```
APM: ArduCopter V4.x.x
Received xxx parameters
```

---

### **ขั้นที่ 2: เช็คสถานะก่อนบิน**

พิมพ์คำสั่งเหล่านี้ใน MAVProxy:

```bash
# ดูสถานะทั่วไป
status

# ดู mode ปัจจุบัน
MAV> mode

# ดู pre-arm checks
MAV> arm list

# ดู EKF status
MAV> param show EK3_ENABLE
MAV> param show AHRS_EKF_TYPE
```

**ถ้าเห็น error ต่างๆ ให้อ่านดูก่อน!**

---

### **ขั้นที่ 3: เปลี่ยน Parameters สำหรับ SITL (ถ้าจำเป็น)**

```bash
# Disable GPS checks (SITL only!)
param set ARMING_CHECK 0

# หรือถ้าต้องการ disable เฉพาะ GPS
param set ARMING_CHECK 388598

# บันทึก parameters
param write
```

⏰ **รอ 2-3 วินาที**

---

### **ขั้นที่ 4: เปลี่ยน Mode**

```bash
# เปลี่ยนเป็น GUIDED
mode GUIDED
```

**เช็คผลลัพธ์:**
- ถ้าสำเร็จจะเห็น: `Mode GUIDED` หรือ `Got COMMAND_ACK: COMMAND_LONG: Accepted`
- ถ้าล้มเหลวจะเห็น: `Mode change to GUIDED failed` + เหตุผล

⏰ **รอ 1-2 วินาที**

---

### **ขั้นที่ 5: Arm มอเตอร์**

```bash
# ลอง arm ปกติก่อน
arm throttle
```

**ถ้าไม่สำเร็จ (มี pre-arm check fail):**
```bash
# ใช้ force เพื่อข้าม checks (ระวัง! ใช้เฉพาะ SITL)
arm throttle force
```

**เช็คผลลัพธ์:**
- ถ้าสำเร็จจะได้ยินเสียงมอเตอร์หมุนใน Gazebo
- ใน console จะเห็น: `ARMED`

⏰ **รอ 2-3 วินาที ให้มอเตอร์พร้อม**

---

### **ขั้นที่ 6: Takeoff**

```bash
# บินขึ้น 3 เมตร
takeoff 3
```

**เช็คผลลัพธ์:**
- เห็น: `Take Off started`
- โดรนในGazebo ค่อยๆ บินขึ้น

---

## 🐛 Troubleshooting

### **ปัญหา: "arm failed: GPS needed"**
**แก้:** 
```bash
param set ARMING_CHECK 0
param write
```
หรือ
```bash
arm throttle force
```

---

### **ปัญหา: "Mode change failed: vehicle not ready"**
**แก้:**
- รอ 10-20 วินาทีให้ EKF เริ่มต้น
- เช็ค: `status` ดู `ekf_ok` ต้องเป็น True

---

### **ปัญหา: "arm failed: Check FS_GCS_ENABLE"**
**แก้:**
```bash
param set FS_GCS_ENABLE 0
param write
```

---

### **ปัญหา: "arm failed: need 3D fix"**
**แก้:**
```bash
param set ARMING_CHECK 388598
param write
```

---

## 📋 คำสั่งครบชุด (Copy-Paste ทีละบรรทัด)

**รอให้ MAVProxy เชื่อมต่อก่อน แล้ว:**

```bash
# 1. Disable arming checks (SITL only)
param set ARMING_CHECK 0

# 2. รอ 2 วินาที
# (นับ 1...2...)

# 3. เปลี่ยน mode
mode GUIDED

# 4. รอ 2 วินาที
# (นับ 1...2...)

# 5. Arm
arm throttle force

# 6. รอ 3 วินาที
# (นับ 1...2...3...)

# 7. Takeoff
takeoff 3
```

---

## 🎯 หลังจากบินขึ้นแล้ว - สั่งบินเพื่อสร้าง Map

**รอจนโดรนถึงความสูง 3m (ประมาณ 10 วินาที)**

```bash
# บินไปข้างหน้า 5m (North)
guided 5 0 3
```

⏰ **รอ 10 วินาที** → ดู RViz จะเห็น Map เริ่มสร้าง! 🗺️

```bash
# บินขวา 5m (East)
guided 5 5 3
```

⏰ **รอ 10 วินาที** → Map ขยายเพิ่ม

```bash
# บินถือหลัง 5m (South)
guided 0 5 3
```

⏰ **รอ 10 วินาที**

```bash
# กลับตำแหน่งเริ่มต้น
rtl
```

หรือ

```bash
# ลงจอดที่ตรงนี้
land
```

---

## 🎓 คำสั่งควบคุมเพิ่มเติม

```bash
# ดูตำแหน่งปัจจุบัน
status

# เปลี่ยนความสูง (อยู่กลางอากาศ)
guided 0 0 5  # ขึ้น 5m

# บินไปจุดที่ต้องการ (x, y, z)
guided X Y Z

# เปลี่ยน mode อื่นๆ
mode LOITER   # ร่อน ณ ที่นั้น
mode LAND     # ลงจอด
mode RTL      # Return to Launch

# Disarm (หลังลงจอดแล้ว)
disarm

# ดู parameters
param show PARAM_NAME
param set PARAM_NAME VALUE

# ออกจาก MAVProxy
exit
```

---

## 💡 Tips สำหรับการทดสอบ SLAM

1. **บินช้าๆ** - ให้ Cartographer ประมวลผลทัน
2. **บินตรง หมุน บินตรง** - สร้าง map ได้ชัดเจน
3. **อย่าบินเร็วเกินไป** - LiDAR อาจไม่ทัน
4. **ดูใน RViz** - เห็น map สร้างแบบ real-time

---

## 📊 Mission Planning (ขั้นสูง)

สร้างไฟล์ `maze_mission.txt`:
```
QGC WPL 110
0	0	0	16	0	0	0	0	0	0	0	1
1	0	3	22	0.0	0.0	0.0	0.0	0	0	3	1
2	0	3	16	0.0	0.0	0.0	0.0	5	0	3	1
3	0	3	16	0.0	0.0	0.0	0.0	5	5	3	1
4	0	3	16	0.0	0.0	0.0	0.0	0	5	3	1
5	0	3	20	0.0	0.0	0.0	0.0	0	0	0	1
```

โหลดใน MAVProxy:
```bash
wp load maze_mission.txt
mode AUTO
```

---

**ลองใหม่ตามคำแนะนำและบอกผลลัพธ์นะครับ!** 🚁

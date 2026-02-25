## 🎓 RViz Cheat Sheet สำหรับ SLAM

### ✅ สิ่งที่ควรเห็นตอนนี้:
- **Grid** (ตารางพื้น)
- **LaserScan** (จุดสีแดงวงกลม = กำแพง)  
- **TF** (แกน XYZ)

### ❌ ถ้ายังไม่เห็นอะไร:
1. เช็ค Fixed Frame = `odom` (ไม่ใช่ map)
2. เช็ค LaserScan Status ไม่มี error
3. ลองคลิกปิด/เปิด displays

---

## 🚁 วิธีสั่งให้โดรนบินเพื่อสร้างแผนที่:

### **Terminal ใหม่:**
```bash
mavproxy.py --master=tcp:127.0.0.1:5760 --console
```

### **คำสั่งใน MAVProxy:**
```
mode GUIDED          # เปลี่ยนโหมด
arm throttle force   # เปิดมอเตอร์
takeoff 3            # บินขึ้น 3 เมตร
```

รอ 5 วินาที แล้ว:
```
guided 5 0 3         # บินไปข้างหน้า 5m
```

รอ 10 วินาที แล้ว:  
```
guided 5 5 3         # บินขวา 5m
```

รอ 10 วินาที แล้ว:
```
rtl                  # กลับบ้าน
```

---

## 📊 เมื่อโดรนเคลื่อนที่:

### **ใน RViz จะเห็น:**
1. **LaserScan** เคลื่อนตามโดรน
2. **Map** เริ่มปรากฏ (สีเทา)
3. แผนที่ค่อยๆ สร้างตามที่โดรนบินผ่าน

### **เมื่อมี Map แล้ว:**
1. ใน RViz คลิก **Global Options**
2. เปลี่ยน **Fixed Frame** จาก `odom` → `map`
3. ตอนนี้มุมมองจะยึดกับแผนที่แทนโดรน

---

## 🎮 การควบคุม RViz View:

### **Current View (ล่างสุดทางซ้าย):**
คลิกแล้วปรับ:
- **Distance** = ระยะห่างจากศูนย์กลาง
- **Pitch** = มุมมองขึ้น/ลง (0=ข้างบน, 1.57=ข้างหน้า)
- **Yaw** = หมุนรอบ
- **Focal Point** = จุดศูนย์กลางที่มอง

**Preset Views:**
- **Top-Down** (มองลงมา): Pitch=1.57, Yaw=0
- **Orbit** (หมุนรอบ): ค่าเริ่มต้น

---

## 🔧 Tips การใช้งาน:

### ถ้า LaserScan เห็นยาก:
1. คลิก **LaserScan**
2. เพิ่ม **Size (m)** เป็น 0.1 หรือ 0.2
3. เปลี่ยน **Color Transformer** = FlatColor
4. เลือกสีที่เห็นชัดเจน

### ถ้า Map โปร่งเกินไป:
1. คลิก **Map**  
2. เพิ่ม **Alpha** เป็น 1.0

### ถ้าหมุนมุมมองแล้วหลง:
1. กด **Views** → **Reset**
2. หรือกด Home ใน 3D View

---

## 📝 คำสั่ง ROS 2 ที่มีประโยชน์:

```bash
# ดู topics ทั้งหมด
ros2 topic list

# ดูข้อมูลจาก topic
ros2 topic echo /scan --once

# ดูความถี่การส่งข้อมูล  
ros2 topic hz /scan

# ดู TF tree
ros2 run tf2_tools view_frames

# บันทึกแผนที่
ros2 run nav2_map_server map_saver_cli -f my_map
```

---

## ❓ Troubleshooting:

| ปัญหา | สาเหตุ | แก้ไข |
|-------|--------|-------|
| ไม่มี Grid | Fixed Frame ผิด | เปลี่ยนเป็น `odom` |
| ไม่มี LaserScan | Bridge ไม่ทำงาน | เช็ค `ros2 topic list` มี `/scan` หรือไม่ |
| ไม่มี Map | โดรนไม่เคลื่อนที่ | สั่งบินในโหมด GUIDED |
| Error: Frame not exist | Frame ที่เลือกไม่มี | ใช้ `odom` หรือ `base_link` |
| หน้าจอดำ | ไม่มี Display เปิด | Add displays หรือเช็ค ✓ checkbox |

---

**เปิด RViz อีกครั้ง:**
```bash
~/ardu_ws/open_slam_rviz.sh
```

ตอนนี้ควรเห็น LaserScan แล้ว! 🎉

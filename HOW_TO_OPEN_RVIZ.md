## 🎯 วิธีเปิด RViz เพื่อดู SLAM Map

มี 3 วิธี:

### วิธีที่ 1: ใช้สคริปต์ (แนะนำ)
```bash
~/ardu_ws/open_slam_rviz.sh
```

### วิธีที่ 2: รันคำสั่งตรงๆ  
```bash
source /opt/ros/humble/setup.bash
source ~/ardu_ws/install/setup.bash
QT_QPA_PLATFORM=xcb ros2 run rviz2 rviz2 -d ~/ardu_ws/slam_view.rviz
```

### วิธีที่ 3: เปิด RViz แล้ว Add Display เอง
```bash
source /opt/ros/humble/setup.bash
QT_QPA_PLATFORM=xcb ros2 run rviz2 rviz2
```

จากนั้นใน RViz:
1. **Fixed Frame** → เปลี่ยนเป็น `map`
2. กด **Add** → เลือก:
   - **Map** → Topic: `/map`
   - **LaserScan** → Topic: `/scan`  
   - **RobotModel**
   - **TF**

---

## ✅ สิ่งที่ควรเห็นใน RViz:
- 🗺️ **แผนที่สีเทา** (Map) - พื้นที่ที่สำรวจแล้ว
- 🔴 **จุดสีแดง** (LaserScan) - ข้อมูลจาก LiDAR
- 🤖 **โมเดลโดรน** (RobotModel)
- 🧭 **Coordinate frames** (TF)

แผนที่จะค่อยๆ สร้างขึ้นตามที่โดรนเคลื่อนที่!

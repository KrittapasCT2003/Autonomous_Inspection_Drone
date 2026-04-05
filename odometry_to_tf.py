#!/usr/bin/env python3
"""
Odometry to TF Publisher
Converts /odometry topic to TF transform (odom -> base_link)
This is needed for SLAM Toolbox to work properly
"""

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

class OdometryToTF(Node):
    def __init__(self):
        super().__init__('odometry_to_tf')
        
        # TF broadcaster
        self.tf_broadcaster = TransformBroadcaster(self)
        
        # Subscribe to odometry
        self.subscription = self.create_subscription(
            Odometry,
            '/odometry',
            self.odometry_callback,
            10)
        
        self.get_logger().info('Odometry to TF node started')
        self.get_logger().info('Subscribing to /odometry')
        self.get_logger().info('Publishing TF: odom -> base_link')
    
    def odometry_callback(self, msg):
        """Convert odometry message to TF transform"""
        
        # Create transform message
        t = TransformStamped()
        
        # Set header
        t.header.stamp = msg.header.stamp
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        
        # Set translation
        t.transform.translation.x = msg.pose.pose.position.x
        t.transform.translation.y = msg.pose.pose.position.y
        t.transform.translation.z = msg.pose.pose.position.z
        
        # Set rotation
        t.transform.rotation = msg.pose.pose.orientation
        
        # Broadcast transform
        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    
    node = OdometryToTF()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

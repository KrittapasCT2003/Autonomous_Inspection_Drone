#!/usr/bin/env python3
"""
Launch file สำหรับควบคุมโดรนด้วย Xbox 360 joystick
รันไฟล์นี้เพื่อเริ่มระบบควบคุมโดรนด้วยจอย
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    """Generate launch description for Xbox joystick drone control"""
    
    return LaunchDescription([
        # Declare launch arguments
        DeclareLaunchArgument(
            'joy_dev',
            default_value='/dev/input/js0',
            description='Joystick device path'
        ),
        
        DeclareLaunchArgument(
            'config_file',
            default_value='xbox_joy_config.yaml',
            description='Joystick configuration file'
        ),
        
        # Joy node - reads from joystick hardware
        Node(
            package='joy',
            executable='joy_node',
            name='joy_node',
            parameters=[{
                'dev': LaunchConfiguration('joy_dev'),
                'deadzone': 0.1,
                'autorepeat_rate': 20.0,
            }],
            output='screen'
        ),
        
        # Xbox drone controller - converts joy to drone commands
        Node(
            package='ardupilot_cartographer',  # or your package name
            executable='xbox_drone_controller.py',
            name='xbox_drone_controller',
            output='screen',
            emulate_tty=True,
        ),
    ])

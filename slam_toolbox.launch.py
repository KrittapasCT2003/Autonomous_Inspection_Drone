#!/usr/bin/env python3
"""Launch SLAM Toolbox for Iris KMITL mapping"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.conditions import IfCondition
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    """Generate launch description for SLAM Toolbox"""
    
    # Get config file path
    config_file = "/home/chokun/ardu_ws/slam_toolbox_config.yaml"
    rviz_config = "/home/chokun/ardu_ws/slam_view.rviz"
    
    # Declare arguments
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    
    rviz_arg = DeclareLaunchArgument(
        'rviz',
        default_value='true',
        description='Launch RViz for visualization'
    )
    
    # Odometry to TF converter
    odometry_to_tf_process = ExecuteProcess(
        cmd=['python3', '/home/chokun/ardu_ws/odometry_to_tf.py'],
        output='screen'
    )
    
    # SLAM Toolbox node
    slam_toolbox_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            config_file,
            {'use_sim_time': LaunchConfiguration('use_sim_time')}
        ],
    )
    
    # RViz using wrapper script to fix library conflicts
    rviz_process = ExecuteProcess(
        cmd=['/home/chokun/ardu_ws/rviz2_wrapper.sh', '-d', rviz_config],
        output='screen',
        condition=IfCondition(LaunchConfiguration('rviz'))
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        rviz_arg,
        odometry_to_tf_process,
        slam_toolbox_node,
        rviz_process,
    ])

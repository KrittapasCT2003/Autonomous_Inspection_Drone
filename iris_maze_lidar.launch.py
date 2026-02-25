#!/usr/bin/env python3
# Launch file for iris_maze with configurable LiDAR (2D/3D)

from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from launch.conditions import IfCondition
import os

def launch_setup(context, *args, **kwargs):
    """Generate launch entities based on lidar_dim parameter."""
    
    pkg_ardupilot_sitl = get_package_share_directory("ardupilot_sitl")
    pkg_gz_description = get_package_share_directory("ardupilot_gz_description")
    pkg_project_bringup = get_package_share_directory("ardupilot_gz_bringup")
    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")
    pkg_project_gazebo = get_package_share_directory("ardupilot_gz_gazebo")
    
    # Get lidar dimension
    lidar_dim = LaunchConfiguration("lidar_dim").perform(context)
    
    # Select appropriate config (model is same, just different config)
    model_name = "iris_with_lidar"
    if lidar_dim == "2":
        rviz_config = "iris_with_lidar.rviz"
        bridge_config = "/home/chokun/ardu_ws/iris_maze_2d_bridge.yaml"
    else:
        rviz_config = "iris_with_lidar.rviz"
        bridge_config = "/home/chokun/ardu_ws/iris_maze_bridge.yaml"
    
    # SITL
    sitl = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare("ardupilot_sitl"),
                "launch",
                "sitl.launch.py",
            ])
        ),
        launch_arguments={
            "transport": "udp4",
            "synthetic_clock": "True",
            "wipe": "False",
            "model": "json",
            "speedup": "1",
            "slave": "0",
            "instance": "0",
            "defaults": os.path.join(pkg_ardupilot_sitl, "config", "default_params", "gazebo-iris.parm") +
                       "," + os.path.join(pkg_ardupilot_sitl, "config", "default_params", "dds_udp.parm"),
            "sim_address": "127.0.0.1",
            "master": "tcp:127.0.0.1:5760",
            "sitl": "127.0.0.1:5501",
        }.items(),
    )
    
    # Gazebo server with maze world
    gz_sim_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            f'{Path(pkg_ros_gz_sim) / "launch" / "gz_sim.launch.py"}'
        ),
        launch_arguments={
            "gz_args": "-v4 -s -r " + f'{Path(pkg_project_gazebo) / "worlds" / "iris_maze.sdf"}'
        }.items(),
    )
    
    # Gazebo GUI
    gz_sim_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            f'{Path(pkg_ros_gz_sim) / "launch" / "gz_sim.launch.py"}'
        ),
        launch_arguments={"gz_args": "-v4 -g"}.items(),
    )
    
    # Robot state publisher
    if "GZ_SIM_RESOURCE_PATH" in os.environ:
        gz_sim_resource_path = os.environ["GZ_SIM_RESOURCE_PATH"]
        if "SDF_PATH" in os.environ:
            sdf_path = os.environ["SDF_PATH"]
            os.environ["SDF_PATH"] = sdf_path + ":" + gz_sim_resource_path
        else:
            os.environ["SDF_PATH"] = gz_sim_resource_path
    
    sdf_file = os.path.join(pkg_gz_description, "models", model_name, "model.sdf")
    with open(sdf_file, "r") as infp:
        robot_desc = infp.read()
    
    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="both",
        parameters=[
            {"robot_description": robot_desc},
            {"frame_prefix": ""},
        ],
    )
    
    # Spawn robot in Gazebo
    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-world", "",
            "-name", "iris",
            "-topic", "/robot_description",
            "-x", "0",
            "-y", "0",
            "-z", "0.194923",
            "-R", "0.0",
            "-P", "0.0",
            "-Y", "0.0",
        ],
        output="screen",
    )
    
    # Bridge for topics
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{
            "config_file": bridge_config,
            "qos_overrides./tf_static.publisher.durability": "transient_local",
        }],
        output="screen",
    )
    
    # RViz
    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", f'{Path(pkg_project_bringup) / "rviz" / rviz_config}'],
        condition=IfCondition(LaunchConfiguration("rviz")),
    )
    
    return [sitl, gz_sim_server, gz_sim_gui, robot_state_publisher, spawn_robot, bridge, rviz]


def generate_launch_description():
    """Generate launch description."""
    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true", description="Open RViz."),
        DeclareLaunchArgument("lidar_dim", default_value="2", description="LiDAR dimension: 2 or 3"),
        OpaqueFunction(function=launch_setup),
    ])

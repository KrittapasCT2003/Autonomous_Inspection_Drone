#!/usr/bin/env python3
# Launch file for iris_kmitl with LiDAR (without micro_ros_agent)

from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from launch.conditions import IfCondition
import os

def generate_launch_description():
    """Launch iris with LiDAR in KMITL world for SLAM."""
    
    # Add KMITL map to GZ_SIM_RESOURCE_PATH
    kmitl_models_path = "/home/chokun/ardu_ws/install"
    if "GZ_SIM_RESOURCE_PATH" in os.environ:
        os.environ["GZ_SIM_RESOURCE_PATH"] = os.environ["GZ_SIM_RESOURCE_PATH"] + ":" + kmitl_models_path
    else:
        os.environ["GZ_SIM_RESOURCE_PATH"] = kmitl_models_path
    
    if "SDF_PATH" in os.environ:
        os.environ["SDF_PATH"] = os.environ["SDF_PATH"] + ":" + kmitl_models_path
    else:
        os.environ["SDF_PATH"] = kmitl_models_path
    
    pkg_ardupilot_sitl = get_package_share_directory("ardupilot_sitl")
    pkg_ardupilot_gazebo = get_package_share_directory("ardupilot_gazebo")
    pkg_gz_description = get_package_share_directory("ardupilot_gz_description")
    pkg_project_bringup = get_package_share_directory("ardupilot_gz_bringup")
    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")
    pkg_project_gazebo = get_package_share_directory("ardupilot_gz_gazebo")

    # SITL only (no DDS agent)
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
                       "," + os.path.join(pkg_ardupilot_sitl, "config", "default_params", "dds_udp.parm") +
                       ",/home/chokun/ardu_ws/mav.parm",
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
            "gz_args": "-v4 -s -r " + f'{Path(pkg_project_gazebo) / "worlds" / "iris_kmitl.sdf"}'
        }.items(),
    )

    # Gazebo GUI
    gz_sim_gui = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            f'{Path(pkg_ros_gz_sim) / "launch" / "gz_sim.launch.py"}'
        ),
        launch_arguments={"gz_args": "-v4 -g"}.items(),
    )

    # Robot state publisher for iris with lidar
    if "GZ_SIM_RESOURCE_PATH" in os.environ:
        gz_sim_resource_path = os.environ["GZ_SIM_RESOURCE_PATH"]
        if "SDF_PATH" in os.environ:
            sdf_path = os.environ["SDF_PATH"]
            os.environ["SDF_PATH"] = sdf_path + ":" + gz_sim_resource_path
        else:
            os.environ["SDF_PATH"] = gz_sim_resource_path

    # Use iris_with_lidar model
    sdf_file = os.path.join(pkg_gz_description, "models", "iris_with_lidar", "model.sdf")
    with open(sdf_file, "r") as infp:
        robot_desc = infp.read()

    # DO NOT use static TF for odom -> base_link!
    # Gazebo odometry plugin will publish this transform dynamically
    # static_tf_odom = Node(
    #     package="tf2_ros",
    #     executable="static_transform_publisher",
    #     name="odom_to_base_link",
    #     arguments=["0", "0", "0", "0", "0", "0", "odom", "base_link"],
    # )

    # Static TF: base_link -> base_scan (LiDAR mount)
    static_tf_scan = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="base_link_to_base_scan",
        arguments=["0", "0", "0.084", "0", "0", "0", "base_link", "base_scan"],
    )

    # robot_state_publisher for joint states (if any)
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

    # Bridge for topics (including LiDAR)
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{
            "config_file": "/home/chokun/ardu_ws/iris_maze_bridge.yaml",
            "qos_overrides./tf_static.publisher.durability": "transient_local",
        }],
        output="screen",
    )

    # RViz with lidar config
    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", f'{Path(pkg_project_bringup) / "rviz" / "iris_with_lidar.rviz"}'],
        condition=IfCondition(LaunchConfiguration("rviz")),
    )

    return LaunchDescription([
        DeclareLaunchArgument("rviz", default_value="true", description="Open RViz."),
        gz_sim_server,
        gz_sim_gui,
        sitl,
        # static_tf_odom,  # REMOVED - use Gazebo odometry instead
        static_tf_scan,
        robot_state_publisher,
        spawn_robot,
        bridge,
        rviz,
    ])

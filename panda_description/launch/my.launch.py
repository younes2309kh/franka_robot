import os
from pathlib import Path

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    SetEnvironmentVariable,
    ExecuteProcess,
    TimerAction,
)
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    panda_description = get_package_share_directory("panda_description")
    panda_description_dir = get_package_share_directory("panda_description")

    # ------------------------
    # Launch arguments
    # ------------------------
    model_arg = DeclareLaunchArgument(name="model", default_value=os.path.join(
                                        panda_description_dir, "urdf", "panda.urdf.xacro"
                                        ),
                                      description="Absolute path to robot urdf file")

    world_arg = DeclareLaunchArgument(
        name="world",
        default_value=os.path.join(panda_description, "worlds", "empty.world"),
        description="World file to load",
    )

    # ------------------------
    # Robot description
    # ------------------------
    ros_distro = os.environ["ROS_DISTRO"]
    is_ignition = "True" if ros_distro == "humble" else "False"

    robot_description = ParameterValue(Command([
            "xacro ",
            LaunchConfiguration("model"),
            " is_ignition:=",
            is_ignition
        ]),
        value_type=str
    )

    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description}]
    )


    # ------------------------
    # Gazebo Classic setup
    # ------------------------
    model_path = str(Path(panda_description).parent.resolve())
    model_path += os.pathsep + os.path.join(panda_description, "models")

    gazebo_model_path = SetEnvironmentVariable(
        "GAZEBO_MODEL_PATH",
        model_path,
    )

    gazebo_server = ExecuteProcess(
        cmd=[
            "gzserver",
            LaunchConfiguration("world"),
            "-s",
            "libgazebo_ros_factory.so",
        ],
        output="screen",
    )

    gazebo_gui = ExecuteProcess(
        cmd=["gzclient"],
        output="screen",
    )

    # ------------------------
    # Spawn robot
    # ------------------------
    spawn_entity = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-entity",
            "panda",
            "-topic",
            "robot_description",
            "-x",
            "0.0",
            "-y",
            "0.0",
            "-z",
            "0.5",
        ],
        output="screen",
    )

    # ------------------------
    # Spawn controllers (DELAYED)
    # ------------------------
    spawn_controllers = TimerAction(
        period=5.0,  # IMPORTANT: wait for gazebo + robot + ros2_control
        actions=[
            Node(
                package="controller_manager",
                executable="spawner",
                arguments=[
                    "joint_state_broadcaster",
                    "arm_controller",
                    "gripper_controller",
                    "--activate-as-group",
                ],
                output="screen",
            )
        ],
    )

    # ------------------------
    # Launch description
    # ------------------------
    return LaunchDescription(
        [
            model_arg,
            world_arg,
            gazebo_model_path,
            robot_state_publisher_node,
            gazebo_server,
            gazebo_gui,
            spawn_entity,
            spawn_controllers,
        ]
    )

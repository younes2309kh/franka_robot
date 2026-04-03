import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    panda_description = get_package_share_directory("panda_description")

    # -----------------------
    # Launch arguments
    # -----------------------
    model_arg = DeclareLaunchArgument(
        name="model",
        default_value=os.path.join(
            panda_description, "urdf", "panda.urdf.xacro"
        ),
        description="Absolute path to robot xacro file"
    )

    world_arg = DeclareLaunchArgument(
        name="world",
        default_value=os.path.join(
            get_package_share_directory("gazebo_ros"),
            "worlds",
            "empty.world"
        ),
        description="Gazebo Classic world file"
    )

    # -----------------------
    # Robot description
    # -----------------------
    robot_description = ParameterValue(
        Command([
            "xacro ",
            LaunchConfiguration("model")
        ]),
        value_type=str
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[
            {
                "robot_description": robot_description,
                "use_sim_time": True
            }
        ],
        output="screen"
    )

    # -----------------------
    # Gazebo Classic
    # -----------------------
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("gazebo_ros"),
                "launch",
                "gazebo.launch.py"
            )
        ),
        launch_arguments={
            "world": LaunchConfiguration("world")
        }.items()
    )

    # -----------------------
    # Spawn robot
    # -----------------------
    spawn_entity = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-topic", "robot_description",
            "-entity", "panda",
            "-x", "0.0",
            "-y", "0.0",
            "-z", "0.5"
        ],
        output="screen"
    )

    return LaunchDescription([
        model_arg,
        world_arg,
        gazebo,
        robot_state_publisher,
        spawn_entity
    ])

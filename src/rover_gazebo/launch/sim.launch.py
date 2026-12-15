import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # 1. Locate packages and files
    pkg_rover_desc = get_package_share_directory('rover_description')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    
    xacro_file = os.path.join(pkg_rover_desc, 'urdf', 'rover.urdf')

    # 2. Expand .xacro -> URDF string using Command
    robot_description_config = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str
    )

    # 3. Node A: Robot State Publisher (broadcasts TF frames using Gazebo's clock)
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description_config,
            'use_sim_time': True
        }],
        output='screen'
    )

    # 4. Action B: Launch Gazebo Harmonic with mars world
    pkg_rover_gazebo = get_package_share_directory('rover_gazebo')
    world_file = os.path.join(pkg_rover_gazebo, 'worlds', 'mars.world.sdf')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items()
    )

    # 5. Node C: Spawn the rover from /robot_description into Gazebo
    spawn_rover = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'marsrover',
            '-topic', 'robot_description',
            '-z', '0.2'
        ],
        output='screen'
    )

    # 6. Node D: Bridge topics between ROS 2 and Gazebo
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'
        ],
        output='screen'
    )

    # 7. Node E: Open RViz2 synced to simulation time
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    return LaunchDescription([
        robot_state_publisher,
        gazebo,
        spawn_rover,
        bridge,
        rviz
    ])


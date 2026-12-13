from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='rover_basics',
            executable='batterynode',
        ),
        Node(
            package='rover_basics',
            executable='set_mode',
        )
    ])

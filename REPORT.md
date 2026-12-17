Task 1 rqt graph-
![rqt graph](media/task1_rqt.png)

Task 2 rqt graph-
![another rqt graph](media/task2_rqt.png)


``ROS2 topic list`` output-
```
/clicked_point
/clock
/cmd_vel
/goal_pose
/initialpose
/joint_states
/odom
/parameter_events
/robot_description
/rosout
/tf
/tf_static
```

``gz topic -l`` output-
```
/clock
/cmd_vel
/gazebo/resource_paths
/gui/camera/pose
/gui/currently_tracked
/gui/track
/joint_states
/odom
/stats
/tf
/world/rover_world/clock
/world/rover_world/dynamic_pose/info
/world/rover_world/pose/info
/world/rover_world/scene/deletion
/world/rover_world/scene/info
/world/rover_world/state
/world/rover_world/stats
/model/marsrover/enable
/world/rover_world/light_config
```



rover driving video - https://drive.google.com/drive/folders/1LS_bjrsLjT2MQ_Lg_bL95F-hM0Xmh9FC


```
Q1)
[teleop node] --(topic: /cmd_vel, type:geometry_msgs/msg/Twist )--> [ ros_gz_bridge ] --(gz topic: /cmd_vel type: gz.msgs.Twist)-->[ diff drive plugin ] --> wheels spin

Q2)diffdrive.listens to /cmd_vel

Q3)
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
    
general format followed is-
ros2 run ros_gz_bridge parameter_bridge /TOPIC@ROS_MSGxGZ_MSG
where x is @ for bidirectional,[ for gazebo to ros,] for ros to gazebo

ros and gazebo topics have the same name here

cmd_vel takes from teleop node and gives it to diff drive plugin
odom takes from gazebo and gives it to RViz
joint states takes the wheel rotation values from gazebo and gives it to robot_state_publisher,which calculates the transform frames and uploads them to /tf 
clock takes time from gazebo and gives it to all ros nodes(with use_sim_time True)
tf takes transform frames from robot_state_publisher and gazebo and gives it to Rviz

Q4)
At startup robot_state_publisher publishes the urdf text into /robot_description topic which is used by RViz to render the rover. During runtime it also publishes tf frames into /tf that tell where every link's frame is relative to its parents.

Q5)
Gazebo publishes its internal clock time onto /clock. use_sim_time tells the node to use /clock instead of the computer time. this helps synchronize the two. or else the tf frames and odometry data coming from gazebo would seem to be in the past or future for ros2,or it might mess up internal velocity calculations in ros2 when gazebo lags due to heavy physics.

```

C1:
healthnode replies with success,but the executor thread gets stuck at call. it is unable to read its "inbox" to see the success message(and there is no other executor thread to do it). to fix this we change cb_group to ReentrantCallbackGroup to allow for multiple executor threads and use a MultiThreadedExecutor() object instead of the default SingleThreadedExecutor() object in rclpy.spin(). 

C2:
all tests were successful
[Terminal screenshots folder](./media/terminalscreenshotsC2/)

C3:
we observe zero packet loss in all cases. this is because our command only modifies the lo network interface settings,but FastDDS uses shared computer memory transport instead.

C4:
1)Changed qos policy of the nodes to BEST_EFFORT from default RELIABILITY(clue was a terminal warning after launch)
2)use\_sim\_time = false(since nothing is publishing on /clock)(clue was seeing no data published on /health_status and looking at that launch file and seeing one random extra line for one of the nodes)
3)added / in front of topic in publisher and subscriber initialization lines in speed\_limiter.(clue was seeing other topics as well under /rover namespace in ros2 topic list. speed\_limiter was listening to those,not to the actual health\_status and cmd_vel\_raw,as well as namespace="rover" in launch file.)

C5:
A timer callback function keeps checking the angle between rover heading and target. if that angle is greater than 0.1 radians,it turns towards the target. if its not,it just moves forward. This callback happens at a high enough frequency that it doesnt overshoot,and keeps recorrecting its path. One issue that happened was i didnt account for skid factor in the physics simulation, by AI suggestion i adjusted the wheel separation in urdf to get it to work. Initially i used raw angle error,but if target and rover heading where in second and third quadrant,this would cause the rover to spin in the wrong direction(170-(-170)=340degrees,instead of actual delta angle of 20 degrees). By AI suggestion implemented arctan() method to wrap it to \[-pi,pi].

import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry


class WayPoint(Node):

    def __init__(self):
        super().__init__('waypoint')
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)
        self.timer2 = self.create_timer(0.05, self.secondtimer_callback)
        self.subscription = self.create_subscription(
            Odometry, '/odom', self.listener_callback, 10
        )

        self.waypoints = [
            (2.0, 0.0),
            (2.0, 2.0),
            (0.0, 2.0),
            (0.0, 0.0)
        ]
        self.current_idx = 0

        self.yaw = None
        self.currentx = None
        self.currenty = None

    def timer_callback(self):
        if self.yaw is None:
            return

        msg = Twist()

        # Stop once all 4 waypoints are completed
        if self.current_idx >= len(self.waypoints):
            self.publisher_.publish(msg)
            return

        tx, ty = self.waypoints[self.current_idx]
        target_yaw = math.atan2(ty - self.currenty, tx - self.currentx)

        # Shortest signed angle error in [-pi, +pi]
        raw_error = target_yaw - self.yaw
        angle_error = math.atan2(math.sin(raw_error), math.cos(raw_error))

        if abs(angle_error) > 0.1:
            msg.linear.x = 0.0
            msg.angular.z = max(-0.6, min(0.6, 1.5 * angle_error))
        else:
            msg.linear.x = 0.2

        self.publisher_.publish(msg)

    def secondtimer_callback(self):
        if self.currentx is None or self.current_idx >= len(self.waypoints):
            return

        tx, ty = self.waypoints[self.current_idx]
        distance = math.hypot(tx - self.currentx, ty - self.currenty)
        if distance < 0.08:
            self.get_logger().info(f'Reached waypoint {self.current_idx}: ({tx}, {ty})')
            self.current_idx += 1

    def listener_callback(self, msg):
        q = msg.pose.pose.orientation
        self.yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        self.currentx = msg.pose.pose.position.x
        self.currenty = msg.pose.pose.position.y


def main(args=None):
    rclpy.init(args=args)
    way_point = WayPoint()
    try:
        rclpy.spin(way_point)
    except KeyboardInterrupt:
        pass
    finally:
        way_point.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()


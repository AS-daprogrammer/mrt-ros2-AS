import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String
from geometry_msgs.msg import Twist
from rover_interfaces.srv import SetMode


class ModeServer(Node):

    def __init__(self):
        super().__init__('mode_server')
        self.mode_pub = self.create_publisher(String, 'mode', 10)
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.srv = self.create_service(SetMode, 'set_mode', self.set_mode_callback)

        self.timer = self.create_timer(0.5, self.timer_callback)
        self.timer_two = self.create_timer(0.05, self.timer_callbacktwo)

        self.mode = 'IDLE'
        self.batterypercentage = None
        self.start = time.time()

        self.create_subscription(Float32, '/battery', self.battery_callback, 10)
        self.create_subscription(Twist, '/cmd_vel', self.cmd_callback, 10)

    def timer_callback(self):
        msg = String()
        msg.data = self.mode
        self.mode_pub.publish(msg)

    def timer_callbacktwo(self):
        if time.time() - self.start > 0.5:
            if self.mode == 'MANUAL':
                self.mode = 'SAFE'
                self.get_logger().warn('Manual cmd_vel timeout! Switching to SAFE and stopping.')
                msg = Twist()
                self.cmd_pub.publish(msg)

    def set_mode_callback(self, request, response):
        if request.mode == 'SAFE':
            self.mode = request.mode
            response.success = True
            response.message = f'Mode set to {self.mode}'
            return response

        if request.mode == 'AUTONOMOUS':
            if self.mode in ('IDLE', 'MANUAL'):
                self.mode = request.mode
                response.success = True
                response.message = f'Mode set to {self.mode}'
            else:
                response.success = False
                response.message = f'Rejected, still {self.mode}'
            return response

        if request.mode == 'MANUAL':
            if self.mode in ('IDLE', 'AUTONOMOUS'):
                self.mode = request.mode
                self.start = time.time()
                response.success = True
                response.message = f'Mode set to {self.mode}'
            else:
                response.success = False
                response.message = f'Rejected, still {self.mode}'
            return response

        if request.mode == 'IDLE':
            if self.batterypercentage is not None and self.batterypercentage > 15:
                self.mode = request.mode
                response.success = True
                response.message = f'Mode set to {self.mode}'
            else:
                response.success = False
                response.message = f'Rejected, still {self.mode}'
            return response

        response.success = False
        response.message = f'Unknown mode: {request.mode}'
        return response

    def battery_callback(self, msg):
        self.batterypercentage = msg.data
        if self.batterypercentage < 15:
            self.mode = 'SAFE'

    def cmd_callback(self, msg):
        self.start = time.time()


def main(args=None):
    rclpy.init(args=args)
    mode_server = ModeServer()
    rclpy.spin(mode_server)
    mode_server.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()


import rclpy
from rclpy.node import Node

from std_msgs.msg import String
from rover_interfaces.srv import SetMode

class ModeServer(Node):

    def __init__(self):
        super().__init__('mode_server')
        self.publisher_ = self.create_publisher(String, 'mode', 10)
        self.srv = self.create_service( SetMode, 'set_mode', self.set_mode_callback)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0
        self.mode = 'Manual'

    def timer_callback(self):
        msg = String()
        msg.data = self.mode
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1

    def set_mode_callback(self, request, response):
        self.mode= request.mode
        self.get_logger().info('Turned mode to %s' % (request.mode))
        response.success = True
        response.message = f'Mode set to {self.mode}'
        

        return response


def main(args=None):
    rclpy.init(args=args)

    mode_server = ModeServer()

    rclpy.spin(mode_server)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    mode_server.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

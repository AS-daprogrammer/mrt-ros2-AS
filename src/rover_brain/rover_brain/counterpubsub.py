import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import Int32


class MinimalSubscriber(Node):

    def __init__(self):
        super().__init__('minimal_subscriber')
        qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT  # <-- Change to ReliabilityPolicy.BEST_EFFORT to match
        )
        self.subscription = self.create_subscription(
            Int32,
            'counter',
            self.listener_callback,
            qos
        )
        self.previousint = None
        self.timer = self.create_timer(30, self.timer_callback)
        self.missingnumberlist = []

    def listener_callback(self, msg):
        if self.previousint is None:
            self.previousint = msg.data
            return
        if msg.data - self.previousint > 1:
            for x in range(self.previousint + 1, msg.data):
                self.missingnumberlist.append(x)
        self.previousint = msg.data

    def timer_callback(self):
        self.get_logger().info(f'Missing numbers: {self.missingnumberlist}')


class MinimalPublisher(Node):

    def __init__(self):
        super().__init__('minimal_publisher')
        qos = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT  # <-- Change to ReliabilityPolicy.RELIABLE to match
        )
        self.publisher_ = self.create_publisher(Int32, 'counter', qos)
        self.timer = self.create_timer(0.01, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = Int32()
        msg.data = self.i
        self.publisher_.publish(msg)
        self.i += 1


def counterpub(args=None):
    rclpy.init(args=args)
    minimal_publisher = MinimalPublisher()
    rclpy.spin(minimal_publisher)
    minimal_publisher.destroy_node()
    rclpy.shutdown()


def countersub(args=None):
    rclpy.init(args=args)
    minimal_subscriber = MinimalSubscriber()
    rclpy.spin(minimal_subscriber)
    minimal_subscriber.destroy_node()
    rclpy.shutdown()


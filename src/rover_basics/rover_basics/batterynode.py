import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32




class MinimalPublisher(Node):

    def __init__(self):
        super().__init__('batterynode')
        self.publisher_ = self.create_publisher(Float32, 'battery', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0
        self.batterypercent=100.0

    def timer_callback(self):
        self.i += 1
        if(self.i%20==0):
            self.batterypercent=self.batterypercent-1
        msg = Float32()
        msg.data = self.batterypercent
        self.publisher_.publish(msg)



def main(args=None):
    rclpy.init(args=args)

    minimal_publisher = MinimalPublisher()

    rclpy.spin(minimal_publisher)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    minimal_publisher.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()


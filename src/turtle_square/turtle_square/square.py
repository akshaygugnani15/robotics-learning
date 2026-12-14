import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class SquareDriver(Node):
    def __init__(self):
        super().__init__('square_driver')
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.tick)  # runs 10 times a second
        self.state = 'FORWARD'
        self.ticks_left = 20  # 20 ticks x 0.1 s = 2 s per side

    def tick(self):
        msg = Twist()
        if self.state == 'FORWARD':
            msg.linear.x = 1.0
        else:
            msg.angular.z = 1.57  # radians per second

        self.pub.publish(msg)

        self.ticks_left -= 1
        if self.ticks_left == 0:
            if self.state == 'FORWARD':
                self.state = 'TURN'
                self.ticks_left = 10  # 10 ticks x 0.1 s = 1 s, about 90 degrees
            else:
                self.state = 'FORWARD'
                self.ticks_left = 20


def main():
    rclpy.init()
    node = SquareDriver()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

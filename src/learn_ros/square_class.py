import math
import rclpy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from rclpy.node import Node

import math

def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle

class Square(Node):
    def __init__(self):
        super().__init__('square_class')
        #self.node = rclpy.create_node('square_class')
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)

        self.pose = {'x': None, 'y': None, 'theta': None}
        self.turn_step = math.pi / 2
        self.distance = 3.0
        self.turn_gain = 2.0
        self.drive_gain = 1.5

        self.phase = 'turn'
        self.turn_goal = None
        self.sides_done = 0
        self.start_x = None
        self.start_y = None
        self.first_x = None
        self.first_y = None

    def on_pose(self, msg):
        self.pose['x'] = msg.x
        self.pose['y'] = msg.y
        self.pose['theta'] = msg.theta

    def step(self):
        if self.pose['theta'] is None:
            return

        if self.turn_goal is None:
            self.turn_goal = normalize_angle(self.pose['theta'] + self.turn_step)
            self.first_x = self.pose['x']
            self.first_y = self.pose['y']
    
        cmd = Twist()

        if self.phase == 'turn':
            error = normalize_angle(self.turn_goal - self.pose['theta'])
            if abs(error) < 0.01:
                self.get_logger().info("Turn Done. Now Driving")
                self.start_x = self.pose['x']
                self.start_y = self.pose['y']
                self.phase = 'drive'
            else:
                cmd.angular.z = max(-2.5, min(2.5, self.turn_gain*error))

        elif self.phase == 'drive':
            dx = self.pose['x'] - self.start_x
            dy = self.pose['y'] - self.start_y
            travelled = math.sqrt(dx*dx + dy*dy)
            error = self.distance - travelled
            if error < 0.03:
                self.sides_done += 1
                self.get_logger().info(f"Arrived(side {self.sides_done}/4)")
                self.turn_goal = normalize_angle(self.turn_goal + self.turn_step)
                self.phase = 'turn'
            else:
                cmd.linear.x = max(0.0, min(2.5, self.drive_gain*error))

        self.pub.publish(cmd)

def main():
    rclpy.init()
    square = Square()
    while rclpy.ok() and square.sides_done < 4:
        rclpy.spin_once(square, timeout_sec=0.05)
        square.step()
    print(f"Distance {math.sqrt((square.first_x - square.pose['x'])**2 + (square.first_y - square.pose['y'])**2)}")
    square.pub.publish(Twist())
    square.destroy_node()
    rclpy.shutdown()

main()

import math
import rclpy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

import math

def init_globals():
    # 1. Declare all variable names first (comma-separated)
    global turn_step, distance, turn_gain, drive_gain
    global phase, turn_goal, start_x, start_y, sides_done

    # 2. Assign their values on separate lines
    turn_step = math.pi / 2
    distance = 3.0
    turn_gain = 2.0
    drive_gain = 1.5

    phase = 'turn'
    turn_goal = None
    start_x = None
    start_y = None
    sides_done = 0

def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle

class Square:
    def __init__(self):
        self.node = rclpy.create_node('square_class')
        self.pub = self.node.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.node.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)

        self.pose = {'x': None, 'y': None, 'theta': None}
        self.phase = 'turn'
        self.turn_goal = None
        self.sides_done = 0

    def on_pose(self, msg):
        self.pose['x'] = msg.x
        self.pose['y'] = msg.y
        self.pose['theta'] = msg.theta
        pass

    def step(self):
        while rclpy.ok():
            rclpy.spin_once(self.node, timeout_sec=0.05)

            if self.pose['theta'] is None:
                continue

            if turn_goal is None:
                turn_goal = normalize_angle(self.pose['theta'] + turn_step)
                first_x = self.pose['x']
                first_y = self.pose['y']
    
            cmd = Twist()

            if phase == 'turn':
                cmd.linear.x = 0.0
                error = normalize_angle(turn_goal - self.pose['theta'])
                if abs(error) < 0.01:
                    self.node.get_logger().info("Turn Done. Now Driving")
                    start_x = self.pose['x']
                    start_y = self.pose['y']
                    phase = 'drive'
                else:
                    cmd.angular.z = max(-2.5, min(2.5, turn_gain*error))
                    self.node.get_logger().info(f"TURN  theta={self.pose['theta']:.2f}  error={error:.2f}")

            elif phase == 'drive':
                cmd.angular.z = 0.0
                dx = self.pose['x'] - start_x
                dy = self.pose['y'] - start_y
                travelled = math.sqrt(dx*dx + dy*dy)
                error = distance - travelled
                if error < 0.03:
                    sides_done += 1
                    self.node.get_logger().info(f"Arrived(side {sides_done}/4)")
                    turn_goal = normalize_angle(turn_goal + turn_step)
                    phase = 'turn'
                else:
                    cmd.linear.x = max(0.0, min(2.5, drive_gain*error))
                    self.node.get_logger().info(f"DRIVE travelled={travelled:.2f}  error={error:.2f}")

            self.pub.publish(cmd)

            if sides_done == 4:
                break

def main():
    rclpy.init()
    square = Square()
    while rclpy.ok() and square.sides_done < 4:
        rclpy.spin_once(square.node, timeout_sec=0.05)
        square.step()
    square.pub.publish(Twist())
    square.node.destroy_node()
    rclpy.shutdown()

main()

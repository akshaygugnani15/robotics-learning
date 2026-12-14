import math
import rclpy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import time

pose = {'x': None, 'y': None, 'theta': None}


def on_pose(msg):
    pose['x'] = msg.x
    pose['y'] = msg.y
    pose['theta'] = msg.theta


rclpy.init()
node = rclpy.create_node('turn_then_drive')
pub = node.create_publisher(Twist, '/turtle1/cmd_vel', 10)
node.create_subscription(Pose, '/turtle1/pose', on_pose, 10)

TARGET_ANGLE = math.pi / 1   # 90 degrees, facing up
DISTANCE = 4.0               # units to drive after turning
TURN_GAIN = 0.5
DRIVE_GAIN = 0.5

phase = 'TURN'
start_x = None
start_y = None

start = time.time()

while rclpy.ok():
    rclpy.spin_once(node, timeout_sec=0.1)

    if pose['theta'] is None:
        continue   # no pose received yet

    cmd = Twist()   # starts as all zeros

    if phase == 'TURN':
        error = TARGET_ANGLE - pose['theta']
        if abs(error) < 0.01:
            print("Turn done. Now driving.")
            start_x = pose['x']
            start_y = pose['y']
            phase = 'DRIVE'
        else:
            cmd.angular.z = TURN_GAIN * error
            print(f"TURN  theta={pose['theta']:.2f}  error={error:.2f}")

    elif phase == 'DRIVE':
        dx = pose['x'] - start_x
        dy = pose['y'] - start_y
        travelled = math.sqrt(dx * dx + dy * dy)
        error = DISTANCE - travelled
        if error < 0.02:
            print("Arrived!")
            break
        cmd.linear.x = DRIVE_GAIN * error
        print(f"DRIVE travelled={travelled:.2f}  error={error:.2f}")

    if time.time() - start > 15:
        node.get_logger().info("Ran out of time")
        break

    pub.publish(cmd)

pub.publish(Twist())   # all zeros means stop
node.destroy_node()
rclpy.shutdown()
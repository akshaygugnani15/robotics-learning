import math
import rclpy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

pose = {'x': None, 'y': None, 'theta': None}

def on_pose(msg):
    pose['x'] = msg.x
    pose['y'] = msg.y
    pose['theta'] = msg.theta

def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle

rclpy.init()
node = rclpy.create_node('square')
pub = node.create_publisher(Twist, '/turtle1/cmd_vel', 10)
node.create_subscription(Pose, '/turtle1/pose', on_pose, 10)

turn_step = math.pi / 2
distance = 3.0
turn_gain = 2.0
drive_gain = 1.5

phase = 'turn'
turn_goal = None
start_x = None
start_y = None
sides_done = 0

while rclpy.ok():
    rclpy.spin_once(node, timeout_sec=0.05)

    if pose['theta'] is None:
        continue

    if turn_goal is None:
        turn_goal = normalize_angle(pose['theta'] + turn_step)
        first_x = pose['x']
        first_y = pose['y']
    
    cmd = Twist()

    if phase == 'turn':
        cmd.linear.x = 0.0
        error = normalize_angle(turn_goal - pose['theta'])
        if abs(error) < 0.01:
            node.get_logger().info("Turn Done. Now Driving")
            start_x = pose['x']
            start_y = pose['y']
            phase = 'drive'
        else:
            cmd.angular.z = max(-2.5, min(2.5, turn_gain*error))
            node.get_logger().info(f"TURN  theta={pose['theta']:.2f}  error={error:.2f}")

    elif phase == 'drive':
        cmd.angular.z = 0.0
        dx = pose['x'] - start_x
        dy = pose['y'] - start_y
        travelled = math.sqrt(dx*dx + dy*dy)
        error = distance - travelled
        if error < 0.03:
            sides_done += 1
            node.get_logger().info(f"Arrived(side {sides_done}/4)")
            #turn_goal = normalize_angle(pose['theta'] + turn_step)
            turn_goal = normalize_angle(turn_goal + turn_step)
            phase = 'turn'
        else:
            cmd.linear.x = max(0.0, min(2.5, drive_gain*error))
            node.get_logger().info(f"DRIVE travelled={travelled:.2f}  error={error:.2f}")

    pub.publish(cmd)

    if sides_done == 4:
            break

rclpy.spin_once(node, timeout_sec=0.2)   # get a fresh pose
closure = math.sqrt((pose['x'] - first_x)**2 + (pose['y'] - first_y)**2)
node.get_logger().info(f"Closure error: {closure:.3f} units")

pub.publish(Twist())


pub.publish(Twist())
node.destroy_node()
rclpy.shutdown()
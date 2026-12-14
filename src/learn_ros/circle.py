import rclpy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose

pose = {'x': None, 'y': None, 'theta': None}

def on_pose(msg):
    pose['x'] = msg.x
    pose['y'] = msg.y
    pose['theta'] = msg.theta

rclpy.init()
node = rclpy.create_node('cirlce')
pub = node.create_publisher(Twist, '/turtle1/cmd_vel', 10)
node.create_subscription(Pose, '/turtle1/pose', on_pose, 10)

cmd = Twist()

while rclpy.ok():
    rclpy.spin_once(node, timeout_sec=0.1)
    cmd.linear.x = 2.0
    cmd.angular.z = 1.5
    pub.publish(cmd)
    node.get_logger().info(f"{cmd}")
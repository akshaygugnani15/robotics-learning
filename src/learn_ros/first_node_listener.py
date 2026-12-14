# See turtle position

import rclpy
from turtlesim.msg import Pose

def on_pose(msg):
    print(f"x={msg.x:.2f}  y={msg.y:.2f}  theta={msg.theta:.2f}")

rclpy.init()
node = rclpy.create_node('pose_listener')
node.create_subscription(Pose, '/turtle1/pose', on_pose, 10)

print("Reading turtle pose...")
rclpy.spin(node)
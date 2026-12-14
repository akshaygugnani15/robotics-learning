# Make turtle move

import time
import rclpy
from geometry_msgs.msg import Twist

rclpy.init()
node = rclpy.create_node('my_first_node')
pub = node.create_publisher(Twist, '/turtle1/cmd_vel', 10)

time.sleep(1)  # give ROS a moment to connect

msg = Twist()
msg.linear.x = 1.0
msg2 = Twist()
msg2.angular.z = 1.57

for i in range(20):
    pub.publish(msg)
    time.sleep(0.1)

for i in range(5):
    pub.publish(msg2)
    time.sleep(0.1)

for i in range(20):
    pub.publish(msg)
    time.sleep(0.1)

node.destroy_node()
rclpy.shutdown()

import time
import rclpy
from std_msgs.msg import Int32

rclpy.init()
node = rclpy.create_node('talker_node')
# pub = node.create_publisher(String, '/robot_chat', 10)
pub = node.create_publisher(Int32, '/robot_chat', 10)

# time.sleep(1)  # give ROS a moment to connect

count = 0
"""
while rclpy.ok():
    # msg = String()
    # msg.data = f"Hello number {count}"
    msg = Int32()
    msg.data = count
    pub.publish(msg)
    print("Sent:", msg.data)
    count += 1
    time.sleep(1)
"""

def timer_callback():
    global count
    msg = Int32()
    msg.data = count
    pub.publish(msg)
    node.get_logger().info(f"Sent:, {msg.data}")
    count += 1

# Calls timer_callback every 1.0 second non-blockingly
node.create_timer(1.0, timer_callback)
# rclpy.spin(node)

try:
    rclpy.spin(node)
except KeyboardInterrupt:
    pass
finally:
    node.destroy_node()
    rclpy.shutdown()

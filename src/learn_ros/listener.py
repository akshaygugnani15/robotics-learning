import rclpy
# from std_msgs.msg import String
from std_msgs.msg import Int32

def on_message(msg):
    # print("Heard:", msg.data)
    node.get_logger().info(f"Heard: {msg.data}")
    if msg.data % 2 == 0:
        # print(f"that's the {msg.data} I'm talking about")
        node.get_logger().info(f"That's the {msg.data} I'm talking about")
    else:
        # print("nahh man")
        node.get_logger().info("nahh man")

rclpy.init()
node = rclpy.create_node('listener_node')
# node.create_subscription(String, '/robot_chat', on_message, 10)
node.create_subscription(Int32, '/robot_chat', on_message, 10)

print("Listening...")
rclpy.spin(node)
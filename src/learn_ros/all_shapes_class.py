import math
import rclpy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import TeleportAbsolute, SetPen

def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle

class Shape:
    def __init__(self, sides, node_name = 'shape', distance = 3.0, start_pose = (6.54, 1.0, 0.0)):
        self.node = rclpy.create_node(node_name)
        self.pub = self.node.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.node.create_subscription(Pose, '/turtle1/pose', self.on_pose, 10)

        self.teleport_client = self.node.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        self.pen_client = self.node.create_client(SetPen, '/turtle1/set_pen')
        self.target_start = start_pose
        self.initialized = False
        
        self.sides = sides
        self.turn_step = 2 * math.pi / sides
        
        self.pose = {'x': None, 'y': None, 'theta': None}
        self.distance = distance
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

    def set_start_point(self):
        x, y, theta = self.target_start

        # 1. Turn pen off
        while not self.pen_client.wait_for_service(timeout_sec=1.0):
            pass
        pen_req = SetPen.Request()
        pen_req.off = 1
        fut = self.pen_client.call_async(pen_req)
        rclpy.spin_until_future_complete(self.node, fut)

        # 2. Teleport to starting position
        while not self.teleport_client.wait_for_service(timeout_sec=1.0):
            pass
        tp_req = TeleportAbsolute.Request()
        tp_req.x = float(x)
        tp_req.y = float(y)
        tp_req.theta = float(theta)
        fut = self.teleport_client.call_async(tp_req)
        rclpy.spin_until_future_complete(self.node, fut)

        # 3. Turn pen back on (default white line, width 3)
        pen_req.off = 0
        pen_req.r, pen_req.g, pen_req.b, pen_req.width = 255, 255, 255, 3
        fut = self.pen_client.call_async(pen_req)
        rclpy.spin_until_future_complete(self.node, fut)

        # Clear old pose so we wait for a fresh reading at the new coordinates
        self.pose = {'x': None, 'y': None, 'theta': None}
        self.initialized = True

    def stop(self):
        self.pub.publish(Twist())

    def step(self):
        if not self.initialized:
            self.set_start_point()
            return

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
                self.node.get_logger().info("Turn Done. Now Driving")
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
                self.node.get_logger().info(f"Arrived side {self.sides_done}/{self.sides}")
                self.turn_goal = normalize_angle(self.turn_goal + self.turn_step)
                self.phase = 'turn'
            else:
                cmd.linear.x = max(0.0, min(2.5, self.drive_gain*error))

        self.pub.publish(cmd)

def main():
    rclpy.init()
    shapes = [
      Shape(sides=4, node_name='square'),
      Shape(sides=6, node_name='hexagon'),
      Shape(sides=8, node_name='octagon'),
    ]

    while rclpy.ok() and not all(s.sides_done == s.sides for s in shapes):
        for s in shapes:
            if s.sides_done < s.sides:
                rclpy.spin_once(s.node, timeout_sec=0.05)
                s.step()
                if s.sides_done == s.sides:
                    s.stop()
                break
    for s in shapes:
        s.stop()
        s.node.destroy_node()

    rclpy.shutdown()

    """
    square = Shape(4)
    hexagon = Shape(6, node_name= 'hexagon')
    while rclpy.ok():
        while square.sides_done < 4:
            rclpy.spin_once(square.node, timeout_sec=0.05)
            square.step()
        while hexagon.sides_done < 6:
            rclpy.spin_once(hexagon.node, timeout_sec=0.05)
            hexagon.step()
        
    square.pub.publish(Twist())
    square.node.destroy_node()
    rclpy.shutdown()
    """

main()
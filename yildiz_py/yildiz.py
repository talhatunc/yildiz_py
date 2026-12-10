import math
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_srvs.srv import Empty
from turtlesim.msg import Pose


class YildizCizici(Node):
    def __init__(self):
        super().__init__('yildiz_cizici')
        self.declare_parameter('kenar', 4.0)

        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.clear_client = self.create_client(Empty, '/clear')

        self.x = 5.5
        self.y = 5.5
        self.yaw = 0.0
        self.pose_alindi = False

    def pose_callback(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.yaw = msg.theta
        self.pose_alindi = True

    def bekle(self, sure=0.05):
        bitis = time.monotonic() + sure
        while True:
            kalan = bitis - time.monotonic()
            if kalan <= 0:
                break
            rclpy.spin_once(self, timeout_sec=kalan)

    def clear_cagir(self):
        while not self.clear_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('/clear servisi bekleniyor...')
        istek = Empty.Request()
        future = self.clear_client.call_async(istek)
        rclpy.spin_until_future_complete(self, future)

    def move(self, hiz, mesafe, ileri=True):
        msg = Twist()
        msg.linear.x = abs(hiz) if ileri else -abs(hiz)
        x0, y0 = self.x, self.y
        while True:
            self.pub.publish(msg)
            self.bekle(0.02)
            if math.hypot(self.x - x0, self.y - y0) >= mesafe:
                break
        msg.linear.x = 0.0
        self.pub.publish(msg)

    def rotate(self, hiz_derece, goreli_derece, saat_yonu=False):
        msg = Twist()
        hiz = math.radians(abs(hiz_derece))
        msg.angular.z = -hiz if saat_yonu else hiz

        onceki_yaw = self.yaw
        toplam_donus = 0.0

        while True:
            self.pub.publish(msg)
            self.bekle(0.02)
            fark = math.atan2(math.sin(self.yaw - onceki_yaw), math.cos(self.yaw - onceki_yaw))
            toplam_donus += abs(math.degrees(fark))
            onceki_yaw = self.yaw
            if toplam_donus >= goreli_derece:
                break

        msg.angular.z = 0.0
        self.pub.publish(msg)

    def go_to_goal(self, x_goal, y_goal):
        msg = Twist()
        while True:
            mesafe = math.hypot(x_goal - self.x, y_goal - self.y)
            istenen = math.atan2(y_goal - self.y, x_goal - self.x)
            hata = math.atan2(math.sin(istenen - self.yaw), math.cos(istenen - self.yaw))

            msg.linear.x = min(1.5, 0.8 * mesafe)
            msg.angular.z = max(-2.5, min(2.5, 3.5 * hata))
            self.pub.publish(msg)
            self.bekle(0.02)

            if mesafe < 0.02:
                break

        msg.linear.x = 0.0
        msg.angular.z = 0.0
        self.pub.publish(msg)

    def set_desired_orientation(self, hiz_derece, hedef_derece):
        hedef_rad = math.radians(hedef_derece)
        while True:
            fark = math.atan2(math.sin(hedef_rad - self.yaw), math.cos(hedef_rad - self.yaw))
            if abs(math.degrees(fark)) < 1.0:
                break
            msg = Twist()
            hiz = math.radians(abs(hiz_derece))
            msg.angular.z = hiz if fark > 0 else -hiz
            self.pub.publish(msg)
            self.bekle(0.02)

        msg = Twist()
        self.pub.publish(msg)

    def yildiz_ciz(self):
        kenar = float(self.get_parameter('kenar').value)

        while not self.pose_alindi:
            rclpy.spin_once(self, timeout_sec=0.1)

        self.go_to_goal(3.0, 3.0)
        self.set_desired_orientation(30.0, 0.0)
        self.clear_cagir()
        self.bekle(0.2)

        for _ in range(5):
            self.move(2.0, kenar, True)
            self.rotate(30.0, 144.0, False)


def main(args=None):
    rclpy.init(args=args)
    node = YildizCizici()
    node.yildiz_ciz()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

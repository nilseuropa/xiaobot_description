#!/usr/bin/env python3
"""Adapt unstamped velocity commands for the Jazzy differential drive controller."""

from geometry_msgs.msg import Twist, TwistStamped
import rclpy
from rclpy.executors import ExternalShutdownException


def main():
    rclpy.init()
    node = rclpy.create_node('cmd_vel_relay')
    publisher = node.create_publisher(TwistStamped, '/diff_drive/_cmd_vel', 1)

    def relay(command):
        stamped = TwistStamped(twist=command)
        stamped.header.stamp = node.get_clock().now().to_msg()
        publisher.publish(stamped)

    node.create_subscription(Twist, '/cmd_vel', relay, 1)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

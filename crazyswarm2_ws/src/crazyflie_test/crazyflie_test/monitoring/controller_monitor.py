#!/usr/bin/env python3

import os
import csv
import sys
import time
import numpy as np
from datetime import datetime
from pathlib import Path
import rclpy
from rclpy.node import Node
from crazyflie_interfaces.msg import LogDataGeneric
from ament_index_python.packages import get_package_share_directory

from crazyflie_test.config_loader import CrazyflieConfig

pkg_name = 'crazyflie_test'

class ControllerMonitor(Node):
    """
    Calculates Error of (x,y,z) pose that is:
    - Estimate: StateEstimationZ (coming from Qualisys)
    - Target: CtrlTargetZ (coming from the algorithm)
    """
    def __init__(self):
        super().__init__("controller_monitor")

        # Load configuration
        package_dir = get_package_share_directory(pkg_name)
        config_path = os.path.join(package_dir,'config','crazyflies.yaml')
        self.config = CrazyflieConfig(config_path)
        self.robots = self.config.get_enabled_robots()

        self.cf_name = "cf_1"
        self.rate = 10.0

        self.estimated_position = None
        self.estimate_time = None
        self.target_position = None
        self.target_time = None
        self.start_time = time.monotonic()

        # CSV Config
        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )
        self.output_dir = (
            Path.home()
            / "crazyflie_logs"
            / f"{self.cf_name}_{timestamp}"
        )
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )
        self.csv_path = (self.output_dir / "tracking_data.csv")
        self.csv_file = open(self.csv_path,"w",newline="")
        self.csv_writer = csv.writer(self.csv_file)
        self.csv_writer.writerow(["time","estimated_x","estimated_y","estimated_z",
                                  "target_x","target_y","target_z",
                                  "error_x","error_y","error_z","error_norm"])

        # Topic Subscriptions
        self.create_subscription(LogDataGeneric,f"/{self.cf_name}/state_estimation",
                                 self.estimate_callback,10)
        self.create_subscription(LogDataGeneric,f"/{self.cf_name}/control_target",
                                 self.target_callback,10)

        self.create_timer(1/self.rate ,self.monitor)
        self.get_logger().info(f"Monitoring {self.cf_name}")
        self.get_logger().info(f"Saving CSV to: {self.csv_path}")

    def estimate_callback(self, msg):
        if len(msg.values) < 3:
            return
        # mm to m
        self.estimated_position = (np.array(msg.values[:3]) / 1000.0)
        self.estimate_time = time.monotonic()

    def target_callback(self, msg):
        if len(msg.values) < 3:
            return
        # mm to m
        self.target_position = (np.array(msg.values[:3]) / 1000.0)
        self.target_time = time.monotonic()

    def monitor(self):
        """ monitoring of data"""
        # Position flag
        if (self.estimated_position is None or self.target_position is None):
            return
        now = time.monotonic()
        # Time Flag
        if (self.estimate_time is None or self.target_time is None or 
            now - self.estimate_time > 0.3 or now - self.target_time > 0.3):
            return

        error = (self.target_position - self.estimated_position)
        error_norm = np.linalg.norm(error)
        t = now - self.target_time

        row = [t, *self.estimated_position, *self.target_position,*error, error_norm]
        self.csv_writer.writerow(row)
        self.csv_file.flush()

        self.get_logger().info(
            f"t={t:.2f}s | "
            f"\nEstimated: {self.estimated_position.round(3)}"
            f"\nTarget:    {self.target_position.round(3)}"
            f"\nError:     {error.round(3)}"
            f"\nNorm:      {error_norm:.3f} m"
        )

    def close_csv(self):
        if not self.csv_file.closed:
            self.csv_file.flush()
            self.csv_file.close()


def main(args=None):
    rclpy.init(args=args)
    node = ControllerMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.close_csv()
        node.get_logger().info(f"CSV saved: {node.csv_path}")
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()
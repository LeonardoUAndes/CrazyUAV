from pathlib import Path

import yaml


class CrazyflieConfig:

    def __init__(self, config_path=None):

        if config_path is None:
            config_path = (
                Path(__file__).parent.parent
                / "config"
                / "crazyflies.yaml"
            )

        self.config_path = Path(config_path)

        with open(self.config_path, "r") as file:
            self.config = yaml.safe_load(file)

        self.robots = self.config.get("robots", {})

        self.validate()

    def validate(self):

        if not self.robots:
            raise ValueError("No Crazyflies configured")

        for name, robot in self.robots.items():

            if not robot.get("enabled", False):
                continue

            if "uri" not in robot:
                raise ValueError(
                    f"Missing URI for Crazyflie {name}"
                )

            if "type" not in robot:
                raise ValueError(
                    f"Missing type for Crazyflie {name}"
                )

    def get_enabled_robots(self):

        return {
            name: robot
            for name, robot in self.robots.items()
            if robot.get("enabled", False)
        }

    def print_robots(self):

        for name, robot in self.get_enabled_robots().items():

            print(f"Crazyflie: {name}")
            print(f"URI: {robot['uri']}")
            print(f"Type: {robot['type']}")
            print("--------------------")

# import copy
# import os
# import yaml

# from pathlib import Path
# from ament_index_python.packages import get_package_share_directory


# class SwarmConfig:

#     def __init__(self, config_file=None):

#         if config_file is None:
#             try:
#                 package_dir = get_package_share_directory(
#                     'crazyflie_test'
#                 )
#                 config_file = os.path.join(
#                     package_dir, 'config', 'crazyflies.yaml'
#                 )
#             except Exception:
#                 # Fallback for development from source
#                 package_dir = Path(__file__).resolve().parents[1]
#                 config_file = package_dir / 'config' / 'crazyflies.yaml'

#         self.config_file = str(config_file)

#         self._load_config()

#     # --------------------------------------------------
#     # Load YAML
#     # --------------------------------------------------

#     def _load_config(self):

#         if not os.path.isfile(self.config_file):
#             raise FileNotFoundError(
#                 f'Configuration file not found: {self.config_file}'
#             )

#         with open(self.config_file, 'r') as file:
#             self.data = yaml.safe_load(file)

#         if not isinstance(self.data, dict):
#             raise ValueError('Invalid YAML configuration.')

#         self.robots = self.data.get('robots', {})
#         self.robot_types = self.data.get('robot_types', {})
#         self.all_config = self.data.get('all', {})

#         if not isinstance(self.robots, dict):
#             raise ValueError("'robots' must be a dictionary.")

#         if not isinstance(self.robot_types, dict):
#             raise ValueError("'robot_types' must be a dictionary.")

#         if not isinstance(self.all_config, dict):
#             raise ValueError("'all' must be a dictionary.")

#         # Validate robot type references
#         for name, robot in self.robots.items():

#             if not isinstance(robot, dict):
#                 raise ValueError(
#                     f"Invalid configuration for robot '{name}'."
#                 )

#             robot_type = robot.get('type')

#             if robot_type and robot_type not in self.robot_types:
#                 raise ValueError(
#                     f"Robot '{name}' references unknown type "
#                     f"'{robot_type}'."
#                 )

#     # --------------------------------------------------
#     # Dictionary merging
#     # --------------------------------------------------

#     @staticmethod
#     def _deep_merge(base, override):

#         result = copy.deepcopy(base)

#         for key, value in override.items():

#             if (
#                 key in result
#                 and isinstance(result[key], dict)
#                 and isinstance(value, dict)
#             ):
#                 result[key] = SwarmConfig._deep_merge(
#                     result[key], value
#                 )

#             else:
#                 result[key] = copy.deepcopy(value)

#         return result

#     # --------------------------------------------------
#     # Robot information
#     # --------------------------------------------------

#     def get_all_robots(self):

#         return list(self.robots.keys())

#     def get_enabled_robots(self):

#         return [
#             name
#             for name, robot in self.robots.items()
#             if robot.get('enabled', False)
#         ]

#     def get_robot_config(self, robot_name):

#         if robot_name not in self.robots:
#             raise KeyError(
#                 f"Robot '{robot_name}' does not exist."
#             )

#         robot = self.robots[robot_name]

#         robot_type = robot.get('type')

#         type_config = self.robot_types.get(
#             robot_type, {}
#         )

#         # Global -> robot type -> individual robot
#         config = self._deep_merge(
#             self.all_config,
#             type_config
#         )

#         config = self._deep_merge(
#             config,
#             robot
#         )

#         return config

#     def get_enabled_robot_configs(self):

#         return {
#             name: self.get_robot_config(name)
#             for name in self.get_enabled_robots()
#         }

#     # --------------------------------------------------
#     # Global configuration
#     # --------------------------------------------------

#     def get_global_config(self):

#         return copy.deepcopy(self.all_config)

#     def get_robot_type_config(self, robot_type):

#         if robot_type not in self.robot_types:
#             raise KeyError(
#                 f"Robot type '{robot_type}' does not exist."
#             )

#         return copy.deepcopy(
#             self.robot_types[robot_type]
#         )

#     # --------------------------------------------------
#     # Convenient accessors
#     # --------------------------------------------------

#     def get_robot_uri(self, robot_name):

#         return self.get_robot_config(robot_name).get('uri')

#     def get_initial_position(self, robot_name):

#         return self.get_robot_config(
#             robot_name
#         ).get('initial_position')

#     def get_battery_config(self, robot_name):

#         return self.get_robot_config(
#             robot_name
#         ).get('battery', {})

#     def get_reference_frame(self, robot_name):

#         return self.get_robot_config(
#             robot_name
#         ).get('reference_frame', 'world')

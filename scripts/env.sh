#!/usr/bin/env bash

# CrazyUAV environment setup
CRAZYUAV_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Source ROS 2 Humble
source /opt/ros/humble/setup.bash

# Colcon autocompletion
if [ -f /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash ]; then
    source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash
fi

# Source Crazyswarm2
if [ -f "$CRAZYUAV_ROOT/crazyswarm2_ws/install/local_setup.bash" ]; then
    source "$CRAZYUAV_ROOT/crazyswarm2_ws/install/local_setup.bash"
fi

# Source custom workspace
if [ -f "$CRAZYUAV_ROOT/uav_test_ws/install/local_setup.bash" ]; then
    source "$CRAZYUAV_ROOT/uav_test_ws/install/local_setup.bash"
fi

# Native simulation firmware bindings
export PYTHONPATH="$CRAZYUAV_ROOT/firmware-bindings/build${PYTHONPATH:+:$PYTHONPATH}"

#export CRAZYUAV_ROOT

echo "> CrazyUAV environment loaded."
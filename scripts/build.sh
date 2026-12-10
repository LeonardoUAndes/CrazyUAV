#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# START BUILD IN A CLEAN ENVIRONMENT
if [[ "${1:-}" != "--isolated" ]]; then
    exec /usr/bin/env -i \
        HOME="$HOME" \
        USER="${USER:-}" \
        PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
        LANG="${LANG:-C.UTF-8}" \
        /bin/bash --noprofile --norc "$0" --isolated
fi

# ROS 2 HUMBLE
source /opt/ros/humble/setup.bash
echo "==================================="
echo "Building CrazyUAV Packages"
echo "==================================="

# BUILD CRAZYSWARM2
echo "Building Crazyswarm2..."
cd "$ROOT/crazyswarm2_ws"

colcon build --symlink-install \
    --cmake-args -DCMAKE_BUILD_TYPE=Release \
    --allow-overriding \
        crazyflie \
        crazyflie_interfaces \
        crazyflie_py \
        crazyflie_sim

# SOURCE CRAZYSWARM2
source "$ROOT/crazyswarm2_ws/install/local_setup.bash"

# BUILD UAV TEST
echo "Building UAV Test..."
cd "$ROOT/uav_test_ws"
colcon build --symlink-install

echo "==================================="
echo "CrazyUAV build completed"
echo "==================================="
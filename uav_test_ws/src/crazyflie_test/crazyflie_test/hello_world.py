"""Takeoff-hover-land for all Crazyflies."""

from crazyflie_py import Crazyswarm

TAKEOFF_DURATION = 2.0
HOVER_DURATION = 2.0
LAND_DURATION = 2.0
TARGET_HEIGHT = 0.7

def main(args=None):

    print("Initializing Crazyswarm...", flush=True)
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    allcfs = swarm.allcfs
    print("Crazyswarm initialized", flush=True)
    print(f"Number of drones: {len(allcfs.crazyflies)}", flush=True)
    print(f"ROS time: {timeHelper.time()}", flush=True)
    print("Sending takeoff command...", flush=True)

    allcfs.takeoff(
        targetHeight=TARGET_HEIGHT,
        duration=TAKEOFF_DURATION
    )
    print("Takeoff command sent", flush=True)
    
    timeHelper.sleep(TAKEOFF_DURATION + HOVER_DURATION)
    print("Sending landing command...", flush=True)
    allcfs.land(
        targetHeight=0.04,
        duration=LAND_DURATION
    )
    timeHelper.sleep(LAND_DURATION)
    print("Experiment finished", flush=True)


if __name__ == '__main__':
    main()
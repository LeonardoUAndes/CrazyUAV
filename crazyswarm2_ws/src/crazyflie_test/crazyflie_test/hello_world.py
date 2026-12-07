"""Takeoff-hover-land for one CF. Useful to validate hardware config."""

from crazyflie_py import Crazyswarm

TAKEOFF_DURATION = 1.0
HOVER_DURATION = 0.5
LAND_DURATION = 2.0

def main(arg=None):
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper

    #timeHelper.sleep(22.0)
    # Select multiple (High level Control):
    swarm.allcfs.takeoff(
        targetHeight=1.0,
        duration=TAKEOFF_DURATION
    )
    timeHelper.sleep(TAKEOFF_DURATION + HOVER_DURATION)
    swarm.allcfs.land(
        targetHeight=0.04,
        duration=LAND_DURATION
    )
    timeHelper.sleep(LAND_DURATION)


if __name__ == '__main__':
    main()
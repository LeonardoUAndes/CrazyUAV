#!/usr/bin/env python3

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def plot_tracking(csv_path):
    """
    Plot target, estimate and error of:
    - (x, y, z) position/pose
    """
    csv_path = Path(csv_path)
    df = pd.read_csv(csv_path)
    if df.empty:
        raise ValueError("CSV file contains no measurements")
    output_dir = csv_path.parent
    t = df["time"].to_numpy()
    axes = ["x", "y", "z"]

    # 1. Position tracking
    fig, axs = plt.subplots(
        3, 1,
        figsize=(12, 9),
        sharex=True
    )
    for i, axis in enumerate(axes):
        axs[i].plot(t,df[f"target_{axis}"],"--",label="Target")
        axs[i].plot(t,df[f"estimated_{axis}"],label="Estimated")
        axs[i].set_ylabel(f"{axis.upper()} position [m]")
        axs[i].legend()
        axs[i].grid(True)

    axs[-1].set_xlabel("Time [s]")
    fig.suptitle("Crazyflie Position Tracking")
    fig.tight_layout()
    fig.savefig(output_dir / "position_tracking.png",dpi=300)
    
    # 2. Tracking error
    fig, axs = plt.subplots(
        3, 1,
        figsize=(12, 9),
        sharex=True
    )
    for i, axis in enumerate(axes):
        axs[i].plot(
            t,
            df[f"error_{axis}"]
        )

        axs[i].axhline(
            0.0,
            color="black",
            linestyle="--"
        )

        axs[i].set_ylabel(
            f"Error {axis.upper()} [m]"
        )

        axs[i].grid(True)

    axs[-1].set_xlabel("Time [s]")
    fig.suptitle("Crazyflie Position Tracking Error")
    fig.tight_layout()
    fig.savefig(output_dir / "tracking_error.png",dpi=300)
    
    # 3. Total position error
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(
        t,
        df["error_norm"],
        label="Position error norm"
    )

    ax.set_xlabel("Time [s]")
    ax.set_ylabel("Position error [m]")
    ax.set_title("Crazyflie Total Position Error")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "error_norm.png",dpi=300)

    # 4. RMSE calculations
    print("\nTracking performance")
    print("----------------------------")

    for axis in axes:
        error = df[f"error_{axis}"].to_numpy()
        rmse = np.sqrt(
            np.mean(error**2)
        )

        print(
            f"RMSE {axis.upper()}: "
            f"{rmse:.4f} m"
        )

    total_rmse = np.sqrt(np.mean(df["error_norm"].to_numpy()**2))
    print(f"Total RMSE: {total_rmse:.4f} m")
    print(f"\nPlots saved to: {output_dir}")

    # 5. XY plane
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.plot(
        df["target_x"],
        df["target_y"],
        "--",
        label="Target trajectory"
    )

    ax.plot(
        df["estimated_x"],
        df["estimated_y"],
        label="Estimated trajectory"
    )

    ax.set_xlabel("X [m]")
    ax.set_ylabel("Y [m]")
    ax.set_title("Crazyflie XY Trajectory Tracking")
    ax.axis("equal")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "xy_trajectory.png",dpi=300)
    plt.show()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path",help="Path to tracking_data.csv")
    args = parser.parse_args()
    plot_tracking(args.csv_path)

if __name__ == "__main__":
    main()
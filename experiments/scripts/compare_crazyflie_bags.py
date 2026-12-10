#!/usr/bin/env python3
"""Compare Ethernet and Wi-Fi Crazyflie ROS 2 SQLite bags.

Run in a ROS 2-sourced shell, e.g. ROS 2 Humble, after building/sourcing
motion_capture_tracking_interfaces and crazyflie_interfaces.
"""

import argparse
import csv
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def read_bag(path, drone):
    from rclpy.serialization import deserialize_message
    from rosidl_runtime_py.utilities import get_message

    conn = sqlite3.connect(str(path))
    try:
        topic_rows = conn.execute('SELECT id, name, type FROM topics').fetchall()
        selected = {'/poses', f'/{drone}/pose', f'/{drone}/status', '/rosout'}
        ids = {tid: (name, get_message(dtype)) for tid, name, dtype in topic_rows if name in selected}
        if '/poses' not in {name for name, _ in ids.values()}:
            raise ValueError(f'{path} does not contain /poses')
        frames = {'mocap': [], 'onboard': [], 'logs': [], 'status': []}
        placeholders = ','.join('?' for _ in ids)
        for tid, stamp, blob in conn.execute(
                f'SELECT topic_id, timestamp, data FROM messages WHERE topic_id IN ({placeholders}) ORDER BY timestamp',
                tuple(ids)):
            topic, cls = ids[tid]
            msg = deserialize_message(blob, cls)
            received = stamp * 1e-9
            if topic == '/poses':
                for item in msg.poses:
                    if item.name == drone:
                        p = item.pose.position
                        frames['mocap'].append((received, p.x, p.y, p.z))
            elif topic == f'/{drone}/pose':
                p = msg.pose.position
                frames['onboard'].append((received, p.x, p.y, p.z))
            elif topic == f'/{drone}/status':
                frames['status'].append(received)
            elif topic == '/rosout':
                frames['logs'].append((received, msg.msg))
        for key in ('mocap', 'onboard'):
            frames[key] = np.asarray(frames[key], dtype=float).reshape(-1, 4)
        return frames
    finally:
        conn.close()


def intervals(data):
    if len(data) < 2:
        return np.array([])
    return np.diff(data[:, 0]) * 1000  # milliseconds


def metrics(data):
    gaps = intervals(data)
    if not len(gaps):
        return {'count': len(data), 'rate_hz': float('nan'), 'std_ms': float('nan'),
                'p95_ms': float('nan'), 'p99_ms': float('nan'), 'max_ms': float('nan'),
                'gaps_gt_20ms': 0}
    return {'count': len(data), 'rate_hz': (len(data)-1) / (data[-1, 0]-data[0, 0]),
            'std_ms': np.std(gaps), 'p95_ms': np.percentile(gaps, 95),
            'p99_ms': np.percentile(gaps, 99), 'max_ms': np.max(gaps),
            'gaps_gt_20ms': int(np.sum(gaps > 20))}


def estimator_errors(mocap, onboard):
    """Position discrepancy at bag receive times, not absolute estimator accuracy."""
    if len(mocap) < 2 or len(onboard) == 0:
        return np.empty((0, 2))
    valid = (onboard[:, 0] >= mocap[0, 0]) & (onboard[:, 0] <= mocap[-1, 0])
    onboard = onboard[valid]
    if len(onboard) == 0:
        return np.empty((0, 2))
    interp = np.column_stack([np.interp(onboard[:, 0], mocap[:, 0], mocap[:, i]) for i in (1, 2, 3)])
    err = np.linalg.norm(onboard[:, 1:4] - interp, axis=1) * 1000
    return np.column_stack((onboard[:, 0], err))


def time_since_start(arr):
    return arr[:, 0] - arr[0, 0]


def save_plot(fig, folder, name):
    fig.tight_layout()
    fig.savefig(folder / name, dpi=180, bbox_inches='tight')
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--wifi', type=Path, required=True, help='Wi-Fi .db3 file')
    ap.add_argument('--ethernet', type=Path, required=True, help='Ethernet .db3 file')
    ap.add_argument('--drone', default='cf_2', help='Qualisys rigid body / Crazyflie name')
    ap.add_argument('--output', type=Path, required=True, help='Folder for ALL figures and CSV results')
    ap.add_argument('--hover-start', type=float, default=None, help='Hover window start, seconds after first recorded pose')
    ap.add_argument('--hover-end', type=float, default=None, help='Hover window end, seconds after first recorded pose')
    args = ap.parse_args()
    for f in (args.wifi, args.ethernet):
        if not f.is_file():
            ap.error(f'File not found: {f}')
    out = args.output.expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    datasets = {'5 GHz Wi-Fi': read_bag(args.wifi, args.drone),
                'Ethernet': read_bag(args.ethernet, args.drone)}
    for label, d in datasets.items():
        print(f'{label}: /poses={len(d["mocap"])} /{args.drone}/pose={len(d["onboard"])} '
              f'/{args.drone}/status={len(d["status"])}')
        if len(d['mocap']) < 2:
            raise ValueError(f'Insufficient /poses measurements for {args.drone} in {label} bag')

    # 1. Altitude: plot relative recording time. Recordings may start at
    # different times relative to takeoff; do not imply phase alignment.
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for label, d in datasets.items():
        data = d['mocap']
        ax.plot(time_since_start(data), data[:, 3], label=label, linewidth=1.6)
    ax.set(title=f'{args.drone}: Qualisys altitude (time since first recorded pose)',
           xlabel='Time since first pose (s)', ylabel='Z (m)')
    ax.grid(alpha=0.25)
    ax.legend()
    save_plot(fig, out, '01_altitude_comparison.png')

    # 2. Timing interval sequence.
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for label, d in datasets.items():
        data = d['mocap']
        ax.plot(time_since_start(data)[1:], intervals(data), label=label, linewidth=0.8, alpha=0.8)
    ax.axhline(10, linestyle='--', color='gray', linewidth=1, label='Nominal 100 Hz')
    ax.set(title=f'{args.drone}: /poses reception intervals', xlabel='Time since first pose (s)', ylabel='Interval (ms)')
    ax.grid(alpha=0.25)
    ax.legend()
    save_plot(fig, out, '02_pose_intervals.png')

    # 3. Timing histogram.
    fig, ax = plt.subplots(figsize=(9, 4.5))
    all_gaps = np.concatenate([intervals(d['mocap']) for d in datasets.values()])
    bins = np.linspace(max(0, np.min(all_gaps)), np.max(all_gaps), 75)
    for label, d in datasets.items():
        ax.hist(intervals(d['mocap']), bins=bins, alpha=0.55, label=label)
    ax.axvline(10, linestyle='--', color='gray', linewidth=1)
    ax.set(title='Qualisys reception interval distribution', xlabel='Interval (ms)', ylabel='Count')
    ax.legend()
    save_plot(fig, out, '03_pose_interval_histogram.png')

    # 4. Estimator-to-mocap position discrepancy. Bag timestamps are receive
    # times: this is NOT a calibrated sensor-to-estimator delay measurement.
    fig, ax = plt.subplots(figsize=(10, 4.5))
    errors = {}
    for label, d in datasets.items():
        e = estimator_errors(d['mocap'], d['onboard'])
        errors[label] = e
        if len(e):
            ax.plot(e[:, 0] - d['mocap'][0, 0], e[:, 1], label=label, linewidth=1.2)
    ax.set(title=f'{args.drone}: onboard estimate vs Qualisys (receive-time aligned)',
           xlabel='Time since first pose (s)', ylabel='Position difference (mm)')
    ax.grid(alpha=0.25)
    if any(len(x) for x in errors.values()):
        ax.legend()
        save_plot(fig, out, '04_estimator_discrepancy.png')
    else:
        plt.close(fig)
        print('No onboard /pose data: skipping estimator discrepancy figure.')

    # 5. Horizontal positions; no arbitrary "hover" interval is asserted.
    fig, ax = plt.subplots(figsize=(6, 6))
    for label, d in datasets.items():
        p = d['mocap']
        ax.plot(p[:, 1], p[:, 2], label=label, linewidth=1.1)
    ax.set(title=f'{args.drone}: horizontal flight path', xlabel='X (m)', ylabel='Y (m)')
    ax.set_aspect('equal', adjustable='datalim')
    ax.grid(alpha=0.25)
    ax.legend()
    save_plot(fig, out, '05_horizontal_trajectory.png')

    # 6. Onboard vs mocap heights, per recording; different sampling rates.
    for label, d in datasets.items():
        if not len(d['onboard']):
            continue
        fig, ax = plt.subplots(figsize=(10, 4.5))
        offset = d['mocap'][0, 0]
        ax.plot(d['mocap'][:, 0] - offset, d['mocap'][:, 3], label='Qualisys', linewidth=1.4)
        ax.plot(d['onboard'][:, 0] - offset, d['onboard'][:, 3], '.', label='Onboard estimate', markersize=3)
        ax.set(title=f'{label}: {args.drone} altitude measurements', xlabel='Time (s)', ylabel='Z (m)')
        ax.grid(alpha=0.25)
        ax.legend()
        slug = 'wifi5g' if label.startswith('5') else 'ethernet'
        save_plot(fig, out, f'06_altitude_onboard_{slug}.png')

    # Optional hover-window XY plot, manually selected (not automatically inferred).
    if (args.hover_start is None) != (args.hover_end is None):
        ap.error('--hover-start and --hover-end must be provided together')
    if args.hover_start is not None:
        if args.hover_end <= args.hover_start:
            ap.error('--hover-end must exceed --hover-start')
        fig, ax = plt.subplots(figsize=(6, 6))
        plotted = False
        for label, d in datasets.items():
            p = d['mocap']
            t = time_since_start(p)
            sel = (t >= args.hover_start) & (t <= args.hover_end)
            if np.count_nonzero(sel) > 2:
                ax.plot((p[sel, 1] - np.mean(p[sel, 1])) * 1000,
                        (p[sel, 2] - np.mean(p[sel, 2])) * 1000,
                        label=label)
                plotted = True
        if plotted:
            ax.set(title=f'{args.drone}: selected hover XY variation',
                   xlabel='X relative to window mean (mm)', ylabel='Y relative to window mean (mm)')
            ax.set_aspect('equal', adjustable='datalim')
            ax.grid(alpha=0.25)
            ax.legend()
            save_plot(fig, out, '07_hover_xy_selected_window.png')
        else:
            plt.close(fig)
            print('Selected hover window does not contain enough samples.')

    # Summary table and numerical results.
    rows = []
    for label, d in datasets.items():
        row = {'connection': label, **metrics(d['mocap']),
               'onboard_count': len(d['onboard']), 'status_count': len(d['status'])}
        e = errors[label]
        row['position_rmse_mm'] = float(np.sqrt(np.mean(e[:, 1]**2))) if len(e) else float('nan')
        row['position_p95_mm'] = float(np.percentile(e[:, 1], 95)) if len(e) else float('nan')
        row['position_max_mm'] = float(np.max(e[:, 1])) if len(e) else float('nan')
        rows.append(row)
    with (out / 'metrics.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print('\nSaved results to:', out)
    for p in sorted(out.iterdir()):
        print(' ', p.name)
    print('\nNOTE: No automatic flight-phase alignment or calibrated end-to-end delay estimation.')


if __name__ == '__main__':
    main()

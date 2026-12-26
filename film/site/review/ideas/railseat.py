"""Partheni 145. Pose a flat truck on the points returned by merikia.track.

The frame is local to the yard. Apply this same transform to the load.
Its columns are forward, across and up. No imports from Blender.
"""
import numpy as np


def pose(points, heights, x):
    """Return a rigid 4 x 4 matrix at an east coordinate on the main line."""
    p = np.asarray(points, float)
    if not np.all(np.diff(p[:, 0]) > 0):
        raise ValueError("Use the eastbound Partheni main line")
    q = np.column_stack((p, np.asarray(heights, float)))
    run = np.r_[0., np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]
    s = np.interp(x, p[:, 0], run)
    if not 0.48 <= s <= run[-1] - 0.48:
        raise ValueError("An axle is off the end of the track")
    # Rail height on both sides follows the centre, with no cant.
    rear, front = np.array([np.interp([s - .48, s + .48], run, v) for v in q.T]).T
    along = front - rear
    along /= np.linalg.norm(along)
    across = np.array([-along[1], along[0], 0.])
    across /= np.linalg.norm(across)
    up = np.cross(along, across)
    m = np.eye(4)
    m[:3, :3] = np.column_stack((along, across, up))
    # The tread rests at local z = .072. Raise the origin for the rail head
    # measured vertically, then offset down the wagon's own normal.
    m[:3, 3] = (front + rear) * .5 + [0., 0., .072] - up * .072
    return m

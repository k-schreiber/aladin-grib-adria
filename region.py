"""Processing region: the single place to change the bounding box."""
import math

LON_MIN = 13.0
LON_MAX = 17.5
LAT_MIN = 42.5
LAT_MAX = 45.4  # 45°24'N: a whole number of DY steps, and reaches 45°22'N on the wind and Copernicus grids
DX = 0.02
DY = 0.02

FORECAST_HOURS = 72  # the wind GRIB holds the hourly steps 0..FORECAST_HOURS of one ALADIN run
# The water GRIB is independent of ALADIN runs: its reference time is 00 UTC of the day of the newest
# Copernicus update and it holds MARINE_HOURS + 1 hourly steps. The file of day D is replaced by the first update
# of day D+1 (waves, about 03:50 UTC), so until then it must cover the runs of D+1 as well: the 00 UTC run
# (complete 03-04:30) ends 96 h and the 06 UTC run (complete 09-10:30) 102 h after 00 UTC of D. 108 h adds a margin
# of 6 h for a late update; a whole missed Copernicus day is not covered and is flagged on the page.
MARINE_HOURS = 108
# Copernicus sometimes serves less than MARINE_HOURS ahead (29-30 Nov 2026: the currents ended at 03 Dec 11 UTC, 83-107 h
# after the reference time, and every water run failed). The water GRIB then simply gets fewer steps, down to this
# minimum: the 72 h of the newest 00 UTC ALADIN run. The page warns when the water file ends before the wind file.
MARINE_MIN_HOURS = 72

# Copernicus Med-MFC grid (currents and waves share it): 1/24 degree from this origin.
COPERNICUS_LON0 = -17.291666
COPERNICUS_LAT0 = 30.1875
COPERNICUS_STEP = 1 / 24


def grid_points(lo, hi, step):
    """Number of points on a regular grid from lo to hi; the box must be a whole number of steps."""
    n = round((hi - lo) / step)
    if abs(lo + n * step - hi) > 1e-9:
        raise ValueError(f"{lo}..{hi} is not a whole number of {step} degree steps")
    return n + 1


def native_axis(origin, lo, hi, step=COPERNICUS_STEP, tol=1e-4):
    """The points of a regular axis (origin + k * step) that lie within lo..hi."""
    first = math.ceil((lo - tol - origin) / step)
    last = math.floor((hi + tol - origin) / step)
    return [origin + k * step for k in range(first, last + 1)]


NX = grid_points(LON_MIN, LON_MAX, DX)
NY = grid_points(LAT_MIN, LAT_MAX, DY)

MARINE_LONS = native_axis(COPERNICUS_LON0, LON_MIN, LON_MAX)
MARINE_LATS = native_axis(COPERNICUS_LAT0, LAT_MIN, LAT_MAX)
MARINE_NX = len(MARINE_LONS)
MARINE_NY = len(MARINE_LATS)

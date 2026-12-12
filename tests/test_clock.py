"""The demo clock: paused it stands still, running it moves at a pace in wall seconds per demo minute."""
import datetime as dt

from app import clock as clock_module

T = dt.datetime(2026, 12, 12, 8, 10)


def test_clock_pace_slows_the_demo_minute():
    wall = [1000.0]
    clock = clock_module.Clock(T, wall=lambda: wall[0])
    assert clock.pace == 1
    clock.set_pace(2)
    clock.start()
    wall[0] += 60
    assert clock.now() == T + dt.timedelta(minutes=30)
    clock.set_pace(1)  # the pace changes from now on, the time already shown stays
    wall[0] += 10
    assert clock.now() == T + dt.timedelta(minutes=40)
    clock.pause()
    wall[0] += 100
    assert clock.now() == T + dt.timedelta(minutes=40)

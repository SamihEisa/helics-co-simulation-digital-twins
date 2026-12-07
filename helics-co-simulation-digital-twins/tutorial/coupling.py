"""A reference example of numerical coupling without a middleware dependency."""
from math import cos, hypot, pi, sin


def coupled_step(x, y, interval):
    # Solve x' = -y exactly over this interval, using a held input y.
    next_x = x - interval * y
    # Solve y' = x exactly over this interval, using a held input x.
    next_y = y + interval * x
    return next_x, next_y


def main():
    horizon = 2 * pi
    exact_x, exact_y = cos(horizon), sin(horizon)
    print("exchanges  interval_s  final_radius   final_error")
    for exchanges in (16, 32, 64, 128):
        interval = horizon / exchanges
        x, y = 1.0, 0.0
        for _ in range(exchanges):
            x, y = coupled_step(x, y, interval)
        print(f"{exchanges:9d}  {interval:10.4f}  {hypot(x, y):12.6f}  "
              f"{hypot(x - exact_x, y - exact_y):12.6f}")


if __name__ == "__main__":
    main()

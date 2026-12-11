"""
EED461: Design and Analysis of Algorithms - Task 4: Point Coloring
Required Technique: Iterative Improvement

Function:
    colorPoints(n: int, points: list[tuple[int, int]]) -> list[str]

Given n distinct points on the plane, color each point 'B' (Black) or 'W' (White)
such that on every horizontal or vertical line containing points, the counts of
the two colors are equal or differ by at most 1.
"""

from collections import defaultdict
import json
import os
import random
import sys


def compute_imbalance(points: list[tuple[int, int]], colors: list[str]) -> int:
    """Compute total imbalance Phi = sum_x max(0, |d_x| - 1) + sum_y max(0, |d_y| - 1)."""
    dx: dict[int, int] = defaultdict(int)
    dy: dict[int, int] = defaultdict(int)
    for (x, y), c in zip(points, colors):
        delta = 1 if c == "B" else -1
        dx[x] += delta
        dy[y] += delta
    phi = sum(max(0, abs(v) - 1) for v in dx.values()) + sum(
        max(0, abs(v) - 1) for v in dy.values()
    )
    return phi


def verify(
    n: int, points: list[tuple[int, int]], colors: list[str]
) -> tuple[bool, str]:
    """Verify that colors has length n, only 'B'/'W', and all lines are balanced."""
    if len(colors) != n or len(points) != n:
        return False, f"Length mismatch: expected {n}, got {len(colors)}"
    if any(c not in ("B", "W") for c in colors):
        return False, "Invalid color character found (expected 'B' or 'W')"

    dx: dict[int, int] = defaultdict(int)
    dy: dict[int, int] = defaultdict(int)
    for (x, y), c in zip(points, colors):
        delta = 1 if c == "B" else -1
        dx[x] += delta
        dy[y] += delta

    for x, diff in dx.items():
        if abs(diff) > 1:
            return False, f"Vertical line x={x} is imbalanced (B - W = {diff})"
    for y, diff in dy.items():
        if abs(diff) > 1:
            return False, f"Horizontal line y={y} is imbalanced (B - W = {diff})"

    return True, "Valid coloring: all horizontal and vertical lines balanced (|B - W| <= 1)."


def colorPoints(
    n: int, points: list[tuple[int, int]], track_history: bool = False
):
    """
    Color n distinct points with 'B' and 'W' using Iterative Improvement.

    Algorithm:
      1. Initialize all points with an initial coloring (e.g., alternating 'B'/'W').
      2. Define the imbalance potential Phi = sum_L max(0, |d_L| - 1), where
         d_L = count_B(L) - count_W(L) for each horizontal/vertical line L.
      3. While Phi > 0, select an imbalanced line L_0 (|d_{L_0}| >= 2) and
         perform an augmenting alternating-path flip:
           - Flip a point of the majority color on L_0.
           - Follow the perpendicular line L_1: if L_1 is now balanced or
             strictly less imbalanced than before, stop.
           - Otherwise, L_1 has an excess of the flipped-to color; pick an
             unused point of that color on L_1, flip it, and continue along
             its perpendicular line.
      4. Each augmenting walk uses each point at most once and strictly reduces
         Phi by at least 2, guaranteeing termination in at most O(n) iterations
         and O(n^2) total time.
    """
    if n == 0:
        return ([], []) if track_history else []

    # Step 1: Initial coloring (all points initially Black 'B')
    colors = ["B"] * n

    # Build line-to-point-indices maps and balance counters d_x, d_y
    x_to_pts: dict[int, list[int]] = defaultdict(list)
    y_to_pts: dict[int, list[int]] = defaultdict(list)
    dx: dict[int, int] = defaultdict(int)
    dy: dict[int, int] = defaultdict(int)

    for idx, (x, y) in enumerate(points):
        x_to_pts[x].append(idx)
        y_to_pts[y].append(idx)
        delta = 1 if colors[idx] == "B" else -1
        dx[x] += delta
        dy[y] += delta

    history = []
    if track_history:
        history.append(
            {
                "iteration": 0,
                "phi": compute_imbalance(points, colors),
                "flipped_indices": [],
                "colors": list(colors),
            }
        )

    iteration = 0

    def flip_point(idx: int) -> None:
        x, y = points[idx]
        if colors[idx] == "B":
            colors[idx] = "W"
            dx[x] -= 2
            dy[y] -= 2
        else:
            colors[idx] = "B"
            dx[x] += 2
            dy[y] += 2

    # Step 2: Iterative Improvement loop
    while True:
        # Find an imbalanced line (vertical first, then horizontal)
        start_axis = None
        start_coord = None
        for x, diff in dx.items():
            if abs(diff) >= 2:
                start_axis = "x"
                start_coord = x
                break
        if start_axis is None:
            for y, diff in dy.items():
                if abs(diff) >= 2:
                    start_axis = "y"
                    start_coord = y
                    break

        if start_axis is None:
            # Phi == 0: all lines balanced!
            break

        iteration += 1
        used = set()
        flipped_in_walk = []

        curr_axis = start_axis
        curr_coord = curr_coord_val = start_coord
        # Majority color to flip on the starting line
        curr_diff = dx[curr_coord] if curr_axis == "x" else dy[curr_coord]
        need_color = "B" if curr_diff >= 2 else "W"

        while True:
            # Find an unused point on (curr_axis, curr_coord) with color == need_color
            candidates = (
                x_to_pts[curr_coord] if curr_axis == "x" else y_to_pts[curr_coord]
            )
            chosen_idx = None
            for idx in candidates:
                if idx not in used and colors[idx] == need_color:
                    chosen_idx = idx
                    break

            assert (
                chosen_idx is not None
            ), f"No unused {need_color} point found on {curr_axis}={curr_coord}"

            used.add(chosen_idx)
            flipped_in_walk.append(chosen_idx)

            # Determine the perpendicular line before flipping
            px, py = points[chosen_idx]
            next_axis = "y" if curr_axis == "x" else "x"
            next_coord = py if curr_axis == "x" else px
            old_next_diff = dy[next_coord] if next_axis == "y" else dx[next_coord]

            flip_point(chosen_idx)
            new_next_diff = dy[next_coord] if next_axis == "y" else dx[next_coord]

            # Check stopping condition on the perpendicular line (must not be start line)
            is_start_line = next_axis == start_axis and next_coord == start_coord
            if not is_start_line:
                # If |new_next_diff| <= 1, the line is balanced (was 1/-1 or improved from 2/-2/3/-3)
                # If |new_next_diff| < |old_next_diff|, the line became strictly less imbalanced
                if abs(new_next_diff) <= 1 or abs(new_next_diff) < abs(old_next_diff):
                    break

            # Otherwise, continue the alternating walk from next_axis, next_coord
            curr_axis = next_axis
            curr_coord = next_coord
            need_color = "B" if new_next_diff >= 2 else "W"

        if track_history:
            history.append(
                {
                    "iteration": iteration,
                    "phi": compute_imbalance(points, colors),
                    "flipped_indices": flipped_in_walk,
                    "colors": list(colors),
                }
            )

    if track_history:
        return colors, history
    return colors


def load_test_file(filepath: str) -> tuple[int, list[tuple[int, int]], str]:
    """Load a test input file (JSON or plain text format)."""
    if filepath.endswith(".json"):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        pts = [tuple(p) for p in data["points"]]
        return len(pts), pts, data.get("name", os.path.basename(filepath))

    points = []
    name = os.path.basename(filepath)
    with open(filepath, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
    n = int(lines[0])
    for line in lines[1 : n + 1]:
        x_str, y_str = line.split()
        points.append((int(x_str), int(y_str)))
    return n, points, name


def print_test_result(name: str, points: list[tuple[int, int]]) -> bool:
    """Run colorPoints, verify, and print detailed formatted output."""
    n = len(points)
    colors, history = colorPoints(n, points, track_history=True)
    ok, msg = verify(n, points, colors)

    print("=" * 68)
    print(f"TEST CASE: {name}")
    print(f"n = {n}, points = {points}")
    print(f"Initial Phi = {history[0]['phi']}  ->  Final Phi = {history[-1]['phi']}  (Iterations: {len(history) - 1})")
    print(f"Colors: {colors}")
    print("Point Assignments:")
    for i, ((x, y), c) in enumerate(zip(points, colors)):
        print(f"  P{i+1} ({x}, {y}) -> {c} ({'Black' if c == 'B' else 'White'})")

    # Line summary
    x_counts = defaultdict(lambda: [0, 0])
    y_counts = defaultdict(lambda: [0, 0])
    for (x, y), c in zip(points, colors):
        idx = 0 if c == "B" else 1
        x_counts[x][idx] += 1
        y_counts[y][idx] += 1

    print("Vertical Lines (x):   " + ", ".join(f"x={x}: {b}B/{w}W" for x, (b, w) in sorted(x_counts.items())))
    print("Horizontal Lines (y): " + ", ".join(f"y={y}: {b}B/{w}W" for y, (b, w) in sorted(y_counts.items())))
    print(f"Verification: {'PASS' if ok else 'FAIL'} - {msg}")
    return ok


def run_stress_tests(num_trials: int = 200) -> bool:
    """Run randomized stress tests to validate correctness across varied inputs."""
    rng = random.Random(42)
    for trial in range(num_trials):
        n = rng.randint(1, 60)
        grid_size = rng.randint(2, 12)
        all_coords = [(x, y) for x in range(grid_size) for y in range(grid_size)]
        if n > len(all_coords):
            n = len(all_coords)
        points = rng.sample(all_coords, n)
        colors = colorPoints(n, points)
        ok, msg = verify(n, points, colors)
        if not ok:
            print(f"STRESS TEST FAILED on trial {trial}: {msg}")
            return False
    print(f"Stress tests: {num_trials}/{num_trials} random configurations PASSED.")
    return True


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    test_dir = os.path.join(base_dir, "test_inputs")

    if len(sys.argv) > 1:
        for path in sys.argv[1:]:
            n, pts, name = load_test_file(path)
            print_test_result(name, pts)
    elif os.path.isdir(test_dir):
        files = sorted(f for f in os.listdir(test_dir) if f.endswith((".txt", ".json")))
        all_ok = True
        for fname in files:
            n, pts, name = load_test_file(os.path.join(test_dir, fname))
            all_ok &= print_test_result(name, pts)
        print("=" * 68)
        all_ok &= run_stress_tests(200)
        sys.exit(0 if all_ok else 1)
    else:
        run_stress_tests(200)

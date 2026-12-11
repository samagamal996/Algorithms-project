def tileDominoes(n: int, missing1: tuple[int, int], missing2: tuple[int, int]):
    if not (2 <= n <= 8):
        return False, []

    total_cells = n * n
    if (total_cells - 2) % 2 != 0:
        return False, []

    r1, c1 = missing1
    r2, c2 = missing2
    if not (0 <= r1 < n and 0 <= c1 < n and 0 <= r2 < n and 0 <= c2 < n):
        return False, []
    if (r1, c1) == (r2, c2):
        return False, []

    # Opposite colors on a standard chessboard have opposite parity of (row + col)
    if ((r1 + c1) & 1) == ((r2 + c2) & 1):
        return False, []

    # Build a serpentine Hamiltonian cycle over the n x n grid (even n) or path
    # For even n, every consecutive pair along a boustrophedon traversal is adjacent
    cycle = []
    for r in range(n):
        if r % 2 == 0:
            for c in range(n):
                cycle.append((r, c))
        else:
            for c in range(n - 1, -1, -1):
                cycle.append((r, c))

    m1_idx = cycle.index((r1, c1))
    m2_idx = cycle.index((r2, c2))
    if m1_idx > m2_idx:
        m1_idx, m2_idx = m2_idx, m1_idx

    dominoes = []

    # Segment 1: strictly between m1_idx and m2_idx
    i = m1_idx + 1
    while i + 1 < m2_idx:
        dominoes.append((cycle[i], cycle[i + 1]))
        i += 2

    # Segment 2: wraps around after m2_idx through the end and up to m1_idx
    after_m2 = cycle[m2_idx + 1 :]
    before_m1 = cycle[:m1_idx]
    wrapped = after_m2 + before_m1

    j = 0
    while j + 1 < len(wrapped):
        dominoes.append((wrapped[j], wrapped[j + 1]))
        j += 2

    expected_count = (total_cells - 2) // 2
    if len(dominoes) != expected_count:
        return False, []

    return True, dominoes


if __name__ == "__main__":
    ok, res = tileDominoes(4, (0, 0), (0, 1))
    print("Possible:", ok, "Dominoes count:", len(res))
    print("First 3 dominoes:", res[:3])
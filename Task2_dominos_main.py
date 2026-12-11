from Task2_dominos_function import tileDominoes


def run_case(n, missing1, missing2):
    ok, res = tileDominoes(n, missing1, missing2)
    print(f"--- n={n}, missing1={missing1}, missing2={missing2} ---")
    print("Possible:", ok, "Dominoes count:", len(res))
    print("First 3 dominoes:", res[:3])
    print()


if __name__ == "__main__":
    # 1. Valid 4x4 board with adjacent opposite-color missing squares
    run_case(4, (0, 0), (0, 1))

    # 2. Valid 2x2 board with opposite-color missing squares
    run_case(2, (0, 0), (0, 1))

    # 3. Valid 4x4 board with internal opposite-color missing squares
    run_case(4, (1, 2), (2, 2))

    # 4. Valid 6x6 board
    run_case(6, (0, 0), (5, 4))

    # 5. Valid 8x8 board (max size)
    run_case(8, (0, 0), (7, 6))

    # 6. Impossible case: odd board size (3x3 -> odd remaining cells)
    run_case(3, (0, 0), (0, 1))

    # 7. Impossible case: same-color missing squares on 4x4
    run_case(4, (0, 0), (2, 2))

    # 8. Out-of-bounds missing square
    run_case(4, (0, 0), (4, 1))

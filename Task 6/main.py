
from functools import lru_cache


def breakAllSquares(n: int) -> list[tuple[int, int]]:

    squares = []
    edge_masks = {}

    # 1. Generate all possible squares
    for size in range(1, n + 1):
        for r in range(n - size + 1):
            for c in range(n - size + 1):

                edges = []

                for k in range(size):

                    # Top edge
                    edges.append((2*r, 2*(c+k)+1))

                    # Bottom edge
                    edges.append((2*(r+size), 2*(c+k)+1))

                    # Left edge
                    edges.append((2*(r+k)+1, 2*c))

                    # Right edge
                    edges.append((2*(r+k)+1, 2*(c+size)))

                square_id = len(squares)
                squares.append(edges)

                # Record which squares each toothpick breaks
                for edge in edges:
                    edge_masks[edge] = (
                        edge_masks.get(edge, 0)
                        | (1 << square_id)
                    )

    choice = {}

    # 2. Dynamic Programming with memoization
    @lru_cache(None)
    def dp(mask):

        # Base case: all squares are broken
        if mask == 0:
            return 0

        best = float("inf")

        # Select the first remaining complete square
        i = (mask & -mask).bit_length() - 1

        # Try removing each toothpick of that square
        for edge in squares[i]:

            new_mask = mask & ~edge_masks[edge]

            cost = 1 + dp(new_mask)

            if cost < best:
                best = cost
                choice[mask] = edge

        return best

    # 3. Initially, all squares are complete
    mask = (1 << len(squares)) - 1

    dp(mask)

    # 4. Reconstruct the optimal solution
    removedToothpicks = []

    while mask:

        edge = choice[mask]

        removedToothpicks.append(edge)

        mask = mask & ~edge_masks[edge]

    return removedToothpicks


# Main program
if __name__ == "__main__":

    n = int(input("Enter board size: "))

    result = breakAllSquares(n)

    print("Minimum toothpicks to remove:", len(result))
    print("Removed toothpicks:", result)

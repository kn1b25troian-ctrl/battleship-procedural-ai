from collections import deque
import random
import statistics
import sys
import time
import tracemalloc
from battleship import BattleshipGame


def deep_getsizeof(obj, seen: set[int] | None = None) -> int:
    """Рекурсивний підрахунок реального обсягу пам'яті об'єкта у байтах."""
    if seen is None:
        seen = set()
    obj_id = id(obj)
    if obj_id in seen:
        return 0
    seen.add(obj_id)
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_getsizeof(k, seen) + deep_getsizeof(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set, deque)):
        size += sum(deep_getsizeof(item, seen) for item in obj)
    elif hasattr(obj, "__dict__"):
        size += deep_getsizeof(obj.__dict__, seen)
    return size


def run_random_simulation(n_games: int = 1000, seed: int = 42) -> tuple[list[int], list[float]]:
    rng = random.Random(seed)
    shots_history: list[int] = []
    times_ms: list[float] = []

    for _ in range(n_games):
        game = BattleshipGame()
        random.seed(rng.randint(0, 10**9))
        game.place_ships_randomly(game.player_board)

        t_start = time.perf_counter()
        shots = 0
        while any('S' in row for row in game.player_board):
            available = [
                (r, c)
                for r in range(game.size)
                for c in range(game.size)
                if game.player_board[r][c] in [' ', 'S']
            ]
            r, c = random.choice(available)
            shots += 1
            game.player_board[r][c] = 'X' if game.player_board[r][c] == 'S' else '*'
        t_end = time.perf_counter()

        shots_history.append(shots)
        times_ms.append((t_end - t_start) * 1000.0)

    return shots_history, times_ms


def run_ai_simulation(
    n_games: int = 1000, use_parity: bool = True, seed: int = 42
) -> tuple[list[int], list[float]]:
    rng = random.Random(seed)
    shots_history: list[int] = []
    times_ms: list[float] = []

    for _ in range(n_games):
        game = BattleshipGame()
        random.seed(rng.randint(0, 10**9))
        game.place_ships_randomly(game.player_board)

        t_start = time.perf_counter()
        shots = 0
        while any('S' in row for row in game.player_board):
            game.bot_turn(use_parity=use_parity, silent=True)
            shots += 1
        t_end = time.perf_counter()

        shots_history.append(shots)
        times_ms.append((t_end - t_start) * 1000.0)

    return shots_history, times_ms


def measure_memory() -> None:
    tracemalloc.start()
    snap_before = tracemalloc.take_snapshot()
    game = BattleshipGame()
    game.place_ships_randomly(game.player_board)
    game.place_ships_randomly(game.bot_board)
    snap_after = tracemalloc.take_snapshot()
    tracemalloc.stop()

    heap_diff = sum(
        stat.size_diff for stat in snap_after.compare_to(snap_before, "lineno") if stat.size_diff > 0
    )
    total_bytes = deep_getsizeof(game)
    board_bytes = deep_getsizeof(game.player_board)

    print(f"Повний розмір екземпляра BattleshipGame (sys.getsizeof): {total_bytes} Б ({total_bytes / 1024:.2f} КБ)")
    print(f"Розмір однієї матриці 10x10 (sys.getsizeof): {board_bytes} Б ({board_bytes / 1024:.2f} КБ)")
    print(f"Приріст виділеної пам'яті в купі (tracemalloc): {heap_diff} Б ({heap_diff / 1024:.2f} КБ)")


if __name__ == "__main__":
    strategies = [
        ("Random (випадковий пошук)", run_random_simulation(1000, seed=42)),
        ("Hunt/Target (без парності)", run_ai_simulation(1000, use_parity=False, seed=42)),
        ("Hunt/Target + парність", run_ai_simulation(1000, use_parity=True, seed=42)),
    ]

    for label, (shots, times) in strategies:
        print(f"\n--- {label} (N = 1000) ---")
        print(f"Середнє: {statistics.mean(shots):.2f}")
        print(f"Медіана: {statistics.median(shots):.1f}")
        print(f"Ст. відхилення: {statistics.stdev(shots):.2f}")
        print(f"Мін / Макс: {min(shots)} / {max(shots)}")
        print(f"Середній час партії: {statistics.mean(times):.3f} мс")

    print("\n--- Оцінка пам'яті ---")
    measure_memory()

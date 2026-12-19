from collections import deque
import random
import time
import numpy as np
import pandas as pd

from Lab1.Zad3.main import tour_length
from Lab2.ZadA2_Wspinaczka import insert, invert, swap


def get_move_pairs(n, move_type):
    """Zwraca wszystkie pary pozycji (i, j) dla danego typu ruchu."""
    if move_type in ("swap", "invert"):
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    elif move_type == "insert":
        return [(i, j) for i in range(n) for j in range(n) if i != j]
    else:
        raise ValueError(f"Nieznany typ ruchu: {move_type}")


def apply_move(s, i, j, move_type):
    """Wykonuje ruch (i, j) zadanego typu i zwraca nową trasę."""
    if move_type == "swap":
        return swap(s, i, j)
    elif move_type == "invert":
        return invert(s, i, j)
    elif move_type == "insert":
        return insert(s, i, j)


def tabu_search(
    s,
    d,
    iterations=300,
    tabu_len=10,
    move_type="invert",
    sample_size=None,
    rng=None,
):
    if rng is None:
        rng = random.Random()

    n = len(s)
    current = s[:]
    current_len = tour_length(current, d)

    best = current[:]
    best_len = current_len

    # Kolejka FIFO o stałej maksymalnej długości
    tabu_list = deque(maxlen=tabu_len)
    all_pairs = get_move_pairs(n, move_type)

    for _ in range(iterations):
        # Wybór całego sąsiedztwa lub losowej próbki
        if sample_size is not None and sample_size < len(all_pairs):
            candidate_pairs = rng.sample(all_pairs, sample_size)
        else:
            candidate_pairs = all_pairs

        best_candidate = None
        best_candidate_len = float("inf")
        best_candidate_attr = None

        for i, j in candidate_pairs:
            attr = (min(i, j), max(i, j)) if move_type == "insert" else (i, j)

            neighbor = apply_move(current, i, j, move_type)
            neighbor_len = tour_length(neighbor, d)

            is_tabu = attr in tabu_list
            aspiration = neighbor_len < best_len  # kryterium aspiracji

            if (not is_tabu) or aspiration:
                if neighbor_len < best_candidate_len:
                    best_candidate = neighbor
                    best_candidate_len = neighbor_len
                    best_candidate_attr = attr

        if best_candidate is None:
            continue

        current = best_candidate
        current_len = best_candidate_len
        tabu_list.append(best_candidate_attr)

        if current_len < best_len:
            best = current[:]
            best_len = current_len

    return best, best_len


if __name__ == "__main__":
    d_29 = pd.read_excel('../Dane/Przykład_TSP_29.xlsx', index_col=0).to_numpy()
    n = len(d_29)

    tabu_lengths = [5, 10, 20, 50]
    n_runs = 5
    wyniki = []

    print(
        "Zad B2: BADANIE DŁUGOŚCI LISTY TABU (TSP 29, ruch: invert,"
        " iteracje=300)"
    )
    for t_len in tabu_lengths:
        lengths = []
        times = []

        for seed in range(1, n_runs + 1):
            rng = random.Random(seed)
            start_tour = list(range(n))
            rng.shuffle(start_tour)

            t0 = time.perf_counter()
            _, best_len = tabu_search(
                start_tour,
                d_29,
                iterations=300,
                tabu_len=t_len,
                move_type="invert",
                sample_size=None,
                rng=rng,
            )
            dt = time.perf_counter() - t0

            lengths.append(best_len)
            times.append(dt)

        wyniki.append({
            "instancja": 29,
            "tabu_len": t_len,
            "min": round(float(np.min(lengths)), 2),
            "srednia": round(float(np.mean(lengths)), 2),
            "sredni_czas_s": round(float(np.mean(times)), 4),
        })

    df_wyniki = pd.DataFrame(wyniki)
    print(df_wyniki.to_string(index=False))

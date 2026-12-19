import math
import random
import time
import pandas as pd
import numpy as np

from Lab1.Zad3.main import tour_length
from Lab2.ZadA2_Wspinaczka import invert, insert, swap


# Pomocnicza funkcja losująca sąsiada dla zadanego typu ruchu
def random_neighbor(s, move_type, rng):
    n = len(s)
    if move_type == "swap":
        i, j = sorted(rng.sample(range(n), 2))
        return swap(s, i, j)
    elif move_type == "invert":
        i, j = sorted(rng.sample(range(n), 2))
        return invert(s, i, j)
    elif move_type == "insert":
        i, j = rng.sample(range(n), 2)
        return insert(s, i, j)


# Zad B1.2
def estimate_T0(d, move_type="invert", n_samples=100, rng=None):
    if rng is None:
        rng = random.Random()

    n = len(d)
    deltas = []

    for _ in range(n_samples):
        s = list(range(n))
        rng.shuffle(s)
        s_prime = random_neighbor(s, move_type, rng)

        delta = tour_length(s_prime, d) - tour_length(s, d)
        if delta > 0:
            deltas.append(delta)

    mean_delta = np.mean(deltas)
    T0 = -mean_delta / math.log(0.8)
    return float(T0)


# Zad B1.1 Symulowane wyżarzanie z wyborem typu ruchu
def simulated_annealing(
    s, d, T0, alpha=0.99, L=200, Tmin=0.001, move_type="invert", rng=None
):
    if rng is None:
        rng = random.Random()

    current = s[:]
    current_len = tour_length(current, d)

    best = current[:]
    best_len = current_len

    T = T0

    while T > Tmin:
        for _ in range(L):
            neighbor = random_neighbor(current, move_type, rng)
            neighbor_len = tour_length(neighbor, d)
            delta = neighbor_len - current_len

            if delta <= 0 or rng.random() < math.exp(-delta / T):
                current = neighbor
                current_len = neighbor_len

                if current_len < best_len:
                    best = current[:]
                    best_len = current_len

        T = alpha * T

    return best, best_len


if __name__ == "__main__":
    d_29 = pd.read_excel('../Dane/Przykład_TSP_29.xlsx', index_col=0).to_numpy()
    d_48 = pd.read_excel('../Dane/Dane_TSP_48.xlsx', index_col=0).to_numpy()

    # Zad B1.2 Sprawdzenie reguły 80%
    rng_t0 = random.Random(1)
    T0_29 = estimate_T0(d_29, move_type="invert", n_samples=200, rng=rng_t0)
    T0_48 = estimate_T0(d_48, move_type="invert", n_samples=200, rng=rng_t0)

    print("=== DOBÓR TEMPERATURY POCZĄTKOWEJ T0 (reguła 80%) ===")
    print(f"Instancja 29: wyznaczone T0 = {T0_29:.2f} (w instrukcji ok. 580)")
    print(f"Instancja 48: wyznaczone T0 = {T0_48:.2f}\n")

    # Zad B1.3 Badanie parametru alpha na instancjach 29 oraz 48
    alphas = [0.9, 0.95, 0.99, 0.995]
    n_runs = 5
    wyniki = []

    instancje = [
        (29, d_29, T0_29),
        (48, d_48, T0_48),
    ]

    print("=== BADANIE PARAMETRU ALPHA (ruch: invert, L=200, Tmin=0.001) ===")
    for inst_name, d, T0 in instancje:
        n = len(d)
        for alpha in alphas:
            lengths = []
            times = []

            for seed in range(1, n_runs + 1):
                rng = random.Random(seed)
                start_tour = list(range(n))
                rng.shuffle(start_tour)

                t0 = time.perf_counter()
                _, best_len = simulated_annealing(
                    start_tour,
                    d,
                    T0=T0,
                    alpha=alpha,
                    L=200,
                    Tmin=0.001,
                    move_type="invert",
                    rng=rng,
                )
                dt = time.perf_counter() - t0

                lengths.append(best_len)
                times.append(dt)

            wyniki.append({
                "instancja": inst_name,
                "alpha": alpha,
                "T0": round(T0, 1),
                "min": round(float(np.min(lengths)), 2),
                "srednia": round(float(np.mean(lengths)), 2),
                "sredni_czas_s": round(float(np.mean(times)), 4),
            })

    df_wyniki = pd.DataFrame(wyniki)
    print(df_wyniki.to_string(index=False))

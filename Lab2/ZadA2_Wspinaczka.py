import random
import time
import pandas as pd

from Lab1.Zad3.main import tour_length



# Zad A2.1 Funkcje swap, insert i invert

def swap(s, i, j):
    new_s = s[:]
    new_s[i], new_s[j] = new_s[j], new_s[i]
    return new_s


def insert(s, i, j):
    new_s = s[:]
    city = new_s.pop(i)
    new_s.insert(j, city)
    return new_s


def invert(s, i, j):
    new_s = s[:]
    new_s[i : j + 1] = reversed(new_s[i : j + 1])
    return new_s


# Zad A2.2 Generator sąsiedztwa
def generate_neighbors(s, move_type):
    n = len(s)
    neighbors = []

    if move_type == 'swap':
        for i in range(n):
            for j in range(i + 1, n):
                neighbors.append(swap(s, i, j))

    elif move_type == 'invert':
        for i in range(n):
            for j in range(i + 1, n):
                neighbors.append(invert(s, i, j))

    elif move_type == 'insert':
        for i in range(n):
            for j in range(n):
                if i != j:
                    neighbors.append(insert(s, i, j))

    return neighbors


# Zad A2.3 Wspinaczka first improvement
def hill_climbing(s, d, move_type='invert'):
    current = s[:]
    current_len = tour_length(current, d)

    while True:
        improved = False
        for neighbor in generate_neighbors(current, move_type):
            neighbor_len = tour_length(neighbor, d)
            if neighbor_len < current_len:
                current = neighbor
                current_len = neighbor_len
                improved = True
                break

        if not improved:
            break

    return current, current_len


# Zad A2.4 Wspinaczka z multistartem - IHC
def ihc(d, k, move_type='invert', rng=None):
    if rng is None:
        rng = random.Random()

    n = len(d)
    best_tour = None
    best_len = float('inf')

    for _ in range(k):
        start_tour = list(range(n))
        rng.shuffle(start_tour)

        tour, length = hill_climbing(start_tour, d, move_type)
        if length < best_len:
            best_len = length
            best_tour = tour

    return best_tour, best_len


# Zad A2.5 porównanie 3 ruchów na instancji 29
if __name__ == '__main__':
    d_29 = pd.read_excel('../Dane/Przykład_TSP_29.xlsx', index_col=0).to_numpy()
    n = len(d_29)
    ruchy = ['swap', 'insert', 'invert']

    print(
        '=== PORÓWNANIE RUCHÓW Z TYCH SAMYCH LOSOWYCH STARTÓW (TSP 29, optimum'
        ' = 2020) ==='
    )
    # 5 różnych startów, ale dla każdego ruchu dokładnie ta sama trasa początkowa
    for seed in range(1, 6):
        rng = random.Random(seed)
        start_tour = list(range(n))
        rng.shuffle(start_tour)
        start_len = tour_length(start_tour, d_29)

        print(f'\nStart #{seed} (długość początkowa: {start_len:.0f}):')
        for ruch in ruchy:
            t0 = time.time()
            best_s, best_l = hill_climbing(start_tour, d_29, move_type=ruch)
            dt = time.time() - t0
            print(f'  {ruch:<7} -> wynik: {best_l:.0f} (czas: {dt:.4f} s)')

    print('\n=== TEST IHC (k = 20 restartów) dla każdego ruchu ===')
    for ruch in ruchy:
        rng = random.Random(42)
        t0 = time.time()
        best_s, best_l = ihc(d_29, k=20, move_type=ruch, rng=rng)
        dt = time.time() - t0
        print(
            f'  IHC ({ruch:<6}, k=20) -> najlepsza długość: {best_l:.0f} (czas:'
            f' {dt:.4f} s)'
        )

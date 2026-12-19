import numpy as np
import pandas as pd
import time

def tour_length(tour, d):
    n = len(tour)
    total = 0

    for i in range(n - 1):
        total += d[tour[i], tour[i + 1]]

    total += d[tour[n - 1], tour[0]]

    return total


def nearest_neighbour(d, start):
    n = len(d)
    tour = [start]
    unvisited = [i for i in range(n) if i != start]
    current = start

    while len(unvisited) > 0:
        distances = d[current, unvisited]
        next_city = unvisited[np.argmin(distances)]

        tour.append(next_city)
        unvisited.remove(next_city)
        current = next_city

    return tour


def results_NN(d, instancja):
    n = len(d)
    tours = []
    lengths = []

    time_start = time.time()

    for start in range(n):
        tour = nearest_neighbour(d, start)
        tours.append(tour)
        lengths.append(tour_length(tour, d))

    elapsed = time.time() - time_start

    best_idx = int(np.argmin(lengths))
    best_tour = [int(city + 1) for city in tours[best_idx]]

    return {
        'instancja': instancja,
        'min': round(np.min(lengths), 1),
        'srednia': round(np.mean(lengths), 1),
        'max': round(np.max(lengths), 1),
        'czas_s': round(elapsed, 3),
        'najlepszy_start': best_idx + 1,
        'najlepsza_trasa': best_tour,
    }

if __name__ == '__main__':
    d_29 = pd.read_excel('../../Dane/Przykład_TSP_29.xlsx', index_col=0).to_numpy()
    d_48 = pd.read_excel('../../Dane/Dane_TSP_48.xlsx', index_col=0).to_numpy()
    d_76 = pd.read_excel('../../Dane/Dane_TSP_76.xlsx', index_col=0).to_numpy()
    d_127 = pd.read_excel('../../Dane/Dane_TSP_127.xlsx', index_col=0).to_numpy()

    tour29 = nearest_neighbour(d_29, 0)
    wynik29 = tour_length(tour29, d_29)
    punkt_kontrolny = 770

    print('--- TEST PRZYKŁAD 29 ---')
    print(f'Trasa (od 1): {[c + 1 for c in tour29]}')
    print(
        f'NN: {wynik29} | Punkt kontrolny: {punkt_kontrolny} | Różnica:'
        f' {wynik29 - punkt_kontrolny}\n'
    )

    # Uruchomienie dla instancji 48, 76 i 127
    wynik48 = results_NN(d_48, 48)
    wynik76 = results_NN(d_76, 76)
    wynik127 = results_NN(d_127, 127)

    wszystkie_wyniki = [wynik48, wynik76, wynik127]

    # 1. Tabela podsumowująca statystyki
    df_podsumowanie = pd.DataFrame(wszystkie_wyniki).drop(
        columns=['najlepsza_trasa']
    )

    print('--- PODSUMOWANIE WYNIKÓW NN ---')
    print(df_podsumowanie.to_string(index=False))

    # 2. Tabela z najlepszymi trasami
    df_trasy = pd.DataFrame({
        f"TSP_{w['instancja']}": pd.Series(w['najlepsza_trasa'], dtype='Int64')
        for w in wszystkie_wyniki
    })

    print('\n--- NAJLEPSZE TRASY (PIERWSZE 10 MIAST) ---')
    print(df_trasy.head(10).to_string(index=False))

    # Zapis do plików CSV
    df_podsumowanie.to_csv('Wyniki/wyniki_NN.csv', index=False)
    df_trasy.to_csv('Wyniki/najlepsze_trasy_NN.csv', index=False)

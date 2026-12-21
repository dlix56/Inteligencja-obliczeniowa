import random
import time
import numpy as np
import pandas as pd

from Lab1.Zad3.main import tour_length
from Lab2.ZadA2_Wspinaczka import ihc
from Lab2.ZadA3_Sym_Wyz import estimate_T0, simulated_annealing
from Lab2.ZadB2_Tabu import tabu_search

INSTANCJE = [48, 76, 127]
N_RUNS = 5
SA_ALPHAS = [0.9, 0.99]
TS_TABU = [10]
IHC_K = [10]
TS_ITER = {48: 500, 76: 2000, 127: 2000}
TS_SAMPLE = {48: None, 76: 300, 127: 300}

NN = {48: 12012.0, 76: 130921.0, 127: 133970.6}
SOLVER = {48: 12063.0, 76: 136566.85, 127: 146316.82}


def start_tour(n, seed):
    rng = random.Random(seed)
    s = list(range(n))
    rng.shuffle(s)
    return s


def zapisz(wyniki, alg, param, n, dlugosci, czasy, trasy):
    i = int(np.argmin(dlugosci))
    wyniki.append({
        'algorytm': alg,
        'parametr': param,
        'instancja': n,
        'min': round(float(np.min(dlugosci)), 2),
        'srednia': round(float(np.mean(dlugosci)), 2),
        'czas_s': round(float(np.mean(czasy)), 3),
        'trasa': ' '.join(str(c + 1) for c in trasy[i]),
    })
    print(f'{alg:<4} {param:<14} {n:>4} -> min {wyniki[-1]["min"]}', flush=True)


if __name__ == '__main__':
    wyniki = []

    for n in INSTANCJE:
        d = pd.read_excel(f'../Dane/Dane_TSP_{n}.xlsx', index_col=0).to_numpy()
        T0 = estimate_T0(d, 'invert', 100, random.Random(0))

        for alpha in SA_ALPHAS:
            dl, cz, tr = [], [], []
            for seed in range(1, N_RUNS + 1):
                t = time.perf_counter()
                s, l = simulated_annealing(start_tour(n, seed), d, T0, alpha, 200, 0.001,
                                           'invert', random.Random(100 + seed))
                cz.append(time.perf_counter() - t); dl.append(l); tr.append(s)
            zapisz(wyniki, 'SA', f'alpha = {alpha}', n, dl, cz, tr)

        for tabu in TS_TABU:
            dl, cz, tr = [], [], []
            for seed in range(1, N_RUNS + 1):
                t = time.perf_counter()
                s, l = tabu_search(start_tour(n, seed), d, TS_ITER[n], tabu, 'invert',
                                   TS_SAMPLE[n], random.Random(100 + seed))
                cz.append(time.perf_counter() - t); dl.append(l); tr.append(s)
            zapisz(wyniki, 'TS', f'tabu = {tabu}', n, dl, cz, tr)

        for k in IHC_K:
            dl, cz, tr = [], [], []
            for seed in range(1, N_RUNS + 1):
                t = time.perf_counter()
                s, l = ihc(d, k, 'invert', random.Random(100 + seed))
                cz.append(time.perf_counter() - t); dl.append(l); tr.append(s)
            zapisz(wyniki, 'IHC', f'restarty = {k}', n, dl, cz, tr)

    df = pd.DataFrame(wyniki)
    df['NN'] = df.instancja.map(NN)
    df['Solver'] = df.instancja.map(SOLVER)
    df['vs_NN_%'] = round(100 * (df.NN - df['min']) / df.NN, 2)

    print('\n=== B3 ===')
    print(df.drop(columns=['trasa']).to_string(index=False))
    df.to_csv('B3_wyniki.csv', index=False)
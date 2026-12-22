import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dasar import *; from concurrent.futures import ProcessPoolExecutor
def kerja(n):
    D, S = bingkai(PILIH['tutup']), bingkai(PILIH[n])
    if n == 'tutup': R = S.astype(np.uint8); k = 'dasar'
    else: p, e, c = sejajar(D, S, (520, 600, 1240, 1060)); R = terapkan(S, p, c).round().astype(np.uint8); k = f'geser {p[2]:.1f},{p[3]:.1f} putar {np.degrees(p[1]):.2f} skala {1 + p[0]:.3f} selisih {e:.1f}'
    np.save(SP + f'l_{n}.npy', R); return n, k
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(kerja, PILIH): print(*r)
    L = []
    for n in PILIH:
        A = np.load(SP + f'l_{n}.npy')[880:1480, 480:1240].copy()
        for g in range(0, 760, 100): A[:, g] = A[:, g] // 2 + 100
        for g in range(20, 600, 100): A[g] = A[g] // 2 + 100
        L.append(A)
    simpan(np.vstack([np.hstack(L[:4]), np.hstack(L[4:])]), SP + 'lib.jpg')

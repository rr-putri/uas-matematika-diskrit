import numpy as np

P  = np.array([[.7, .2, .1],      # urutan: Cerah, Berawan, Hujan
               [.3, .4, .3],
               [.2, .3, .5]])
PV = [400, 250, 100]
T, N = 30, 10_000

def step(s, u, w2):
    net = s + u + PV[w2] - 350
    kurang, buang = max(0, -net), max(0, net - 200)
    return min(200, max(0, net)), 1000*u + 1600*kurang, kurang, buang

# 1) DP mundur
V   = np.zeros((T+1, 5, 3))
pol = np.zeros((T, 5, 3), int)
for t in reversed(range(T)):
    for i in range(5):
        for w in range(3):
            q = {}
            for u in range(0, 201 - 50*i, 50):
                q[u] = 0
                for w2 in range(3):
                    s2, biaya, _, _ = step(50*i, u, w2)
                    q[u] += P[w, w2] * (biaya + V[t+1, s2//50, w2])
            pol[t, i, w] = min(q, key=q.get)
            V[t, i, w]   = min(q.values())

staf = lambda t, s, w: 200 - s if w == 2 else 0
dp   = lambda t, s, w: pol[t, s//50, w]

# 2) Monte Carlo dengan lintasan cuaca yang sama
rng   = np.random.default_rng(1)
hasil = np.zeros((N, 2, 3))       # biaya, kekurangan, PV terbuang
for n in range(N):
    cuaca = [1]                   # kondisi awal: Berawan
    for t in range(T):
        cuaca.append(rng.choice(3, p=P[cuaca[-1]]))
    for k, aturan in enumerate([staf, dp]):
        s = 0
        for t in range(T):
            u = aturan(t, s, cuaca[t])
            s, b, kr, bg = step(s, u, cuaca[t+1])
            hasil[n, k] += [b, kr, bg]

# 3) Ringkasan
nama = ["Total biaya (Rp)", "Energi dibeli siang (kWh)", "PV terbuang (kWh)"]
rata = hasil.mean(axis=0)
print(f"Rata-rata {N} pengulangan, {T} hari")
print(f"{'Ukuran':<28}{'Staf':>14}{'DP':>14}")
for j, x in enumerate(nama):
    print(f"{x:<28}{rata[0, j]:>14,.1f}{rata[1, j]:>14,.1f}")

d = hasil[:, 0, 0] - hasil[:, 1, 0]
galat = 1.96 * d.std(ddof=1) / np.sqrt(N)
print(f"\nPenghematan DP : Rp{d.mean():,.0f} +/- {galat:,.0f} (IK 95%)")
print(f"DP lebih murah : {(d > 0).mean():.1%} lintasan")

# 4) Contoh satu lintasan 30 hari, hari demi hari
print("\nContoh satu lintasan (s = isi baterai sebelum membeli)")
print(f"{'Hari':>4} {'Besok':<8}|{'s':>5}{'u':>5}{'Biaya staf':>12} |{'s':>5}{'u':>5}{'Biaya DP':>12}")
label = ["Cerah", "Berawan", "Hujan"]
rng = np.random.default_rng(7)
w, s, total = 1, [0, 0], [0, 0]
for t in range(T):
    w2 = rng.choice(3, p=P[w])
    baris = f"{t+1:>4} {label[w2]:<8}"
    for k, aturan in enumerate([staf, dp]):
        u = aturan(t, s[k], w)
        s2, b, _, _ = step(s[k], u, w2)
        baris += f"|{s[k]:>5}{u:>5}{b:>12,} "
        s[k] = s2
        total[k] += b
    print(baris)
    w = w2
print(f"Total staf Rp{total[0]:,} | total DP Rp{total[1]:,}")

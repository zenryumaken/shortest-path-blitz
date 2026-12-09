import os
from heapq import heappush, heappop

def main():
    hp = heappop
    hs = heappush
    d = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    o = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    l = os.listdir(d)
    f = next((x for x in l if x.endswith(".in")), l[0])
    a = list(map(int, open(d + "/" + f, "rb").read().split()))
    n, m, q = a[0], a[1], a[2]
    r = [-1] * q
    if m == 0:
        j = 3
        for k in range(q):
            if a[j] == a[j + 1]:
                r[k] = 0
            j += 2
    else:
        b = {}
        j = 3 + 3 * m
        for k in range(q):
            s, t = a[j], a[j + 1]
            j += 2
            y = b.get(s)
            if y is None:
                b[s] = {t: [k]}
            else:
                z = y.get(t)
                if z is None:
                    y[t] = [k]
                else:
                    z.append(k)
        e = 3 + 3 * m
        dist = [0] * n
        seen = [0] * n
        tgt = [0] * n
        mk = 0
        if m * 2 < 3 * n:
            g = [[] for _ in range(n)]
            p = [x.append for x in g]
            for u, v, w in zip(a[3:e:3], a[4:e:3], a[5:e:3]):
                p[u]((v, w))
            for s, tg in b.items():
                mk += 1
                dist[s] = 0
                seen[s] = mk
                for t in tg:
                    tgt[t] = mk
                h = [(0, s)]
                rem = len(tg)
                while h:
                    du, u = hp(h)
                    if seen[u] != mk or du != dist[u]:
                        continue
                    if tgt[u] == mk:
                        rem -= 1
                        for k in tg[u]:
                            r[k] = du
                        if rem == 0:
                            break
                    for v, w in g[u]:
                        nd = du + w
                        if seen[v] != mk or nd < dist[v]:
                            if seen[v] != mk:
                                seen[v] = mk
                            dist[v] = nd
                            hs(h, (nd, v))
        else:
            g = [[] for _ in range(n)]
            p = [x.append for x in g]
            mw = 0
            for u, v, w in zip(a[3:e:3], a[4:e:3], a[5:e:3]):
                if w > mw:
                    mw = w
                p[u]((w << 15) | v)
            if mw <= 1000 and len(b) <= 10:
                B = mw + 1
                bk = [[] for _ in range(B)]
                done = [0] * n
                for s, tg in b.items():
                    mk += 1
                    dist[s] = 0
                    seen[s] = mk
                    for t in tg:
                        tgt[t] = mk
                    used = [0]
                    bk[0].append(s)
                    pend = 1
                    cur = 0
                    bi = 0
                    rem = len(tg)
                    while pend:
                        while not bk[bi]:
                            cur += 1
                            bi += 1
                            if bi == B:
                                bi = 0
                        c = bk[bi]
                        while c:
                            u = c.pop()
                            pend -= 1
                            if done[u] == mk or dist[u] != cur:
                                continue
                            done[u] = mk
                            if tgt[u] == mk:
                                rem -= 1
                                for k in tg[u]:
                                    r[k] = cur
                                if rem == 0:
                                    break
                            for y in g[u]:
                                v = y & 32767
                                nd = cur + (y >> 15)
                                if seen[v] != mk or nd < dist[v]:
                                    if seen[v] != mk:
                                        seen[v] = mk
                                    dist[v] = nd
                                    j2 = nd % B
                                    bj = bk[j2]
                                    if not bj:
                                        used.append(j2)
                                    bj.append(v)
                                    pend += 1
                        if rem == 0:
                            break
                    for j2 in used:
                        bk[j2].clear()
            else:
                for s, tg in b.items():
                    mk += 1
                    dist[s] = 0
                    seen[s] = mk
                    for t in tg:
                        tgt[t] = mk
                    h = [s]
                    rem = len(tg)
                    while h:
                        x = hp(h)
                        du = x >> 15
                        u = x & 32767
                        if seen[u] != mk or du != dist[u]:
                            continue
                        if tgt[u] == mk:
                            rem -= 1
                            for k in tg[u]:
                                r[k] = du
                            if rem == 0:
                                break
                        for y in g[u]:
                            v = y & 32767
                            nd = du + (y >> 15)
                            if seen[v] != mk or nd < dist[v]:
                                if seen[v] != mk:
                                    seen[v] = mk
                                dist[v] = nd
                                hs(h, (nd << 15) | v)
    with open(o + "/" + (f[:-3] + ".out" if f.endswith(".in") else f + ".out"), "wb") as fh:
        fh.write(("\n".join(map(str, r)) + "\n").encode())

main()

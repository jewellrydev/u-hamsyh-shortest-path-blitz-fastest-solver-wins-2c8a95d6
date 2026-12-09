import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    with open(os.path.join(in_dir, names[0]), "rb") as f:
        data = f.read().split()
    nums = list(map(int, data))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    ans = [-1] * q
    if m == 0:
        # No edges: only s == t reaches.
        for i in range(q):
            s = nums[3 + 2 * i]
            t = nums[3 + 2 * i + 1]
            if s == t:
                ans[i] = 0
        with open(os.path.join(out_dir, names[0][:-3] + ".out"), "w") as f:
            f.write("\n".join(map(str, ans)))
            f.write("\n")
        return
    adj = [[] for _ in range(n)]
    p = 3
    maxw = 0
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        if w > maxw:
            maxw = w
        adj[u].append((v, w))
    # Group queries by source; dedupe identical (s, t) pairs.
    by_src = {}
    for i in range(q):
        s = nums[p + 2 * i]
        t = nums[p + 2 * i + 1]
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t: [i]}
        else:
            lst = d.get(t)
            if lst is None:
                d[t] = [i]
            else:
                lst.append(i)
    dist = None
    for s, targets in by_src.items():
        # Queries with s == t are answered 0 without a search.
        need = 0
        for t, idxs in targets.items():
            if t == s:
                for i in idxs:
                    ans[i] = 0
            else:
                need += 1
        if need == 0:
            continue
        # Fresh distance list (C-speed allocation) and a bytearray flag
        # marking this source's targets, so the hot loop does cheap
        # indexed checks instead of dict lookups on every pop.
        dist = [INF] * n
        tgt_flag = bytearray(n)
        for t in targets:
            tgt_flag[t] = 1
        dist[s] = 0
        if maxw <= 8:
            # Dial buckets: with max edge weight C, every live distance
            # lies within [cur, cur + C], so C + 1 circular buckets hold
            # them all; no heap, no log factor.
            B = maxw + 1
            buckets = [[] for _ in range(B)]
            buckets[0].append(s)
            done = bytearray(n)
            pending = 1
            cur = 0
            while pending:
                while not buckets[cur % B]:
                    cur += 1
                b = buckets[cur % B]
                u = b.pop()
                pending -= 1
                if done[u] or dist[u] != cur:
                    continue
                done[u] = 1
                if tgt_flag[u]:
                    need -= 1
                    if need == 0:
                        for i in targets[u]:
                            ans[i] = cur
                        break
                    for i in targets[u]:
                        ans[i] = cur
                for v, w in adj[u]:
                    nd = cur + w
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd % B].append(v)
                        pending += 1
            continue
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap:
            d0, u = pop(heap)
            if d0 != dist[u]:
                continue
            if tgt_flag[u]:
                need -= 1
                if need == 0:
                    for i in targets[u]:
                        ans[i] = d0
                    break
                for i in targets[u]:
                    ans[i] = d0
            for v, w in adj[u]:
                nd = d0 + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
    with open(os.path.join(out_dir, names[0][:-3] + ".out"), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


main()

"""第19章。教学运行时，不生成机器码。用逐次输出检查侧出口和栈上替换。"""
from collections import Counter, defaultdict
from itertools import product


def reference(data):
    total, log = 0, []
    for i, x in enumerate(data):
        t = 3*i + 1
        if x < 0:
            total += t - x
        elif x == 0:
            total += t
            log.append(total)
            continue
        total += 2*x
        log.append(total)
    return log


class Runtime:
    """两个预先写好的特化片段。第一次从 B1 录到主路，从 B3 录到另一条路。"""
    def __init__(self, threshold=2):
        self.threshold = threshold
        self.count = Counter({1: 0})
        self.paths, self.links = {}, set()
        self.events = Counter()

    def install(self, path):
        p = path[0]
        assert path in ((1, 2, 5, 6), (3, 5, 6))
        self.paths[p] = path
        for q in ({3, 4, 7} if p == 1 else {1, 7}):
            self.count.setdefault(q, 0)
        if {1, 3} <= self.paths.keys():
            self.links = {(1, 3), (3, 1)}
        self.events["install"] += 1

    def evict(self, p):
        self.links = {(a, b) for a, b in self.links if a != p and b != p}
        del self.paths[p]
        self.count[p] = 0

    def run(self, data, compensate=True):
        i, total, t, pc, log = 0, 0, None, 1, []
        recording, source = [], None
        while i < len(data):
            x = data[i]
            if source is not None and (source, pc) in self.links:
                assert pc in self.paths
                self.events["direct"] += 1
            source = None
            if not recording and pc in self.paths:
                source = pc
                self.events["hit"] += 1
                if pc == 1:
                    # 热路不求 t。出侧门才把 t 补给 B3 或 B4。
                    if x <= 0:
                        if compensate:
                            t = 3*i + 1
                        pc = 3 if x < 0 else 4
                        self.events["side"] += 1
                        continue
                else:
                    assert pc == 3
                    total += t - x
                total += 2*x
                pc = 6
            else:
                if not recording and pc in self.count:
                    self.count[pc] += 1
                    if self.count[pc] > self.threshold and pc in (1, 3):
                        recording = [pc]
                elif recording:
                    recording.append(pc)
                if pc == 1:
                    t = 3*i + 1
                    pc = 3 if x < 0 else 2
                    continue
                if pc == 2:
                    pc = 4 if x == 0 else 5
                    continue
                if pc == 3:
                    total += t - x
                    pc = 5
                    continue
                if pc == 4:
                    total += t
                    pc = 6
                    continue
                if pc == 5:
                    total += 2*x
                    pc = 6
                    continue
            assert pc == 6
            log.append(total)
            i += 1
            if recording:
                # 限定模板。走错路径时保留模拟结果，下次再尝试。
                if tuple(recording) in ((1, 2, 5, 6), (3, 5, 6)) and i < len(data):
                    self.install(tuple(recording))
                recording = []
            pc = 1
        return log


def migratory_sum(data, switch):
    """在第 switch 次迭代之前，从逻辑下标转到字节偏移，遇类型或溢出回退。"""
    i, acc, log = 0, 0, []
    while i < switch:
        acc += data[i]
        log.append(acc)
        i += 1
    offset, bound = 4*i, 4*len(data)
    while offset < bound:
        x = data[offset//4]
        if not all(type(v) is int and -(1 << 31) <= v < (1 << 31) for v in (x, acc)):
            break
        candidate = acc + x
        if not -(1 << 31) <= candidate < (1 << 31):
            break
        acc = candidate
        log.append(acc)
        offset += 4
    i = offset//4
    resumed = i
    while i < len(data):
        acc += data[i]
        log.append(acc)
        i += 1
    return log, resumed


def affected(dependencies, changed):
    rev = defaultdict(set)
    for body, inputs in dependencies.items():
        for key in inputs:
            rev[key].add(body)
    seen, work = set(changed), list(changed)
    while work:
        key = work.pop()
        for body in rev[key] - seen:
            seen.add(body)
            work.append(body)
    return seen


def cost(n, h, base=20, fast=5, compile_cost=300, profile=1):
    return min(n, h)*(base + profile) + (compile_cost + (n-h)*fast if n > h else 0)


def main():
    print("n, baseline, threshold=4, threshold=20")
    for n in (4, 5, 20, 21, 24, 25, 40, 42, 100):
        print(n, 20*n, cost(n, 4), cost(n, 20))
    for h in (4, 20):
        first = next(n for n in range(1, 200) if cost(n, h) < 20*n)
        assert first == (25 if h == 4 else 42)

    warm = [1, 2, 1, -1, -2, -3, 4, 0, -1, 1]
    r = Runtime()
    assert r.run(warm) == reference(warm)
    assert len(r.paths) == 2 and r.events["direct"]
    print("warm", r.events, reference(warm))
    for xs in product((-1, 0, 2), repeat=7):
        assert r.run(xs) == reference(xs)
        assert Runtime(1).run(xs) == reference(xs)
    r.evict(3)
    assert not r.links and 3 not in r.paths
    assert r.run(warm) == reference(warm) and 3 in r.paths
    broken = Runtime()
    sample = [1, 1, 1, 0]
    assert broken.run(sample, False) != reference(sample)
    print("missing compensation", reference(sample), Runtime().run(sample, False))

    cases = 0
    for xs in product((1, -3, (1 << 31)-1, 0.5), repeat=5):
        prefix = [sum(xs[:i]) for i in range(1, len(xs)+1)]
        for split in range(6):
            actual, _ = migratory_sum(xs, split)
            assert actual == prefix
            cases += 1
    assert migratory_sum([1, 2**31-1, 5], 0)[1] == 1
    assert migratory_sum([2, 3, 0.5, 4], 1)[1] == 2
    deps = {"foo": {"fee"}, "bar": {"foo"}, "fee": {"bar"}, "independent": {"other"}}
    assert affected(deps, {"fee"}) == {"fee", "foo", "bar"}
    print("OK: 4374 trace checks,", cases, "OSR checks, eviction and invalidation")


if __name__ == "__main__":
    main()

"""Appendix B. Reference checks for the representations, Python 3.9+."""
from itertools import product
from math import gcd
from random import Random


class Sparse:
    def __init__(self, m):
        self.dense = [0] * m
        self.sparse = [0] * m
        self.n = 0

    def __contains__(self, x):
        if not 0 <= x < len(self.sparse):
            raise IndexError(x)
        j = self.sparse[x]
        return 0 <= j < self.n and self.dense[j] == x

    def add(self, x):
        if x not in self:
            self.dense[self.n] = x
            self.sparse[x] = self.n
            self.n += 1

    def erase(self, x):
        if x in self:
            j = self.sparse[x]
            y = self.dense[self.n - 1]
            self.dense[j] = y
            self.sparse[y] = j
            self.n -= 1

    def clear(self):
        self.n = 0

    def members(self):
        return self.dense[:self.n]


def check_sparse():
    s = Sparse(8)
    for x in [5, 2, 7]:
        s.add(x)
    s.erase(2)
    assert (s.sparse[2], s.dense[1], 2 in s) == (1, 7, False)
    s.clear()
    s.add(4)
    s.add(6)
    assert (s.sparse[2], s.dense[1], 2 in s) == (1, 6, False)
    s.clear()
    for x in [1, 2, 4]:
        s.add(x)
    i = 0
    while i < s.n:
        if s.dense[i] % 2:
            i += 1
        else:
            s.erase(s.dense[i])
    assert s.members() == [1]
    for value in [-1, 8]:
        try:
            s.add(value)
        except IndexError:
            continue
        raise AssertionError("unchecked ID")
    rng = Random(2026)
    count = 0
    for m in [1, 2, 8, 17, 65]:
        s, ref = Sparse(m), set()
        for _ in range(4000):
            x, op = rng.randrange(m), rng.randrange(50)
            if op == 0:
                s.clear()
                ref.clear()
            elif op < 28:
                s.add(x)
                ref.add(x)
            else:
                s.erase(x)
                ref.discard(x)
            assert s.n == len(ref) and set(s.members()) == ref
            assert all((v in s) == (v in ref) for v in range(m))
            count += 1
    return count


def merge(a, b, op):
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            if op in ("union", "diff"):
                out.append(a[i])
            i += 1
        elif a[i] > b[j]:
            if op == "union":
                out.append(b[j])
            j += 1
        else:
            if op != "diff":
                out.append(a[i])
            i += 1
            j += 1
    if op != "inter":
        out.extend(a[i:])
    if op == "union":
        out.extend(b[j:])
    return out


def bits(values):
    return sum(1 << x for x in values)


def complement(data, m):
    words = bytearray(bits(data).to_bytes((m + 7) // 8, "little"))
    for i, byte in enumerate(words):
        words[i] = 255 ^ byte
    if m % 8:
        words[-1] &= (1 << (m % 8)) - 1
    return int.from_bytes(words, "little")


def check_sets():
    subsets = [{x for x in range(6) if mask >> x & 1} for mask in range(64)]
    for a, b in product(subsets, repeat=2):
        x, y = bits(a), bits(b)
        for op, expect, actual in [("union", a | b, x | y),
                                    ("inter", a & b, x & y),
                                    ("diff", a - b, x & ~y)]:
            assert merge(sorted(a), sorted(b), op) == sorted(expect)
            assert actual == bits(expect)
    for m in range(66):
        u = set(range(m))
        for a in [set(), u, {0, 7, 8} & u, set(range(1, m, 2))]:
            assert complement(a, m) == bits(u - a)
    assert complement({0, 7, 8}, 10) == 0x027E
    return len(subsets) ** 2


def check_graphs():
    # Each edge stores (source, sink, nextOut, nextIn).
    def visit(head, link):
        seen = []
        while head is not None:
            assert head not in seen
            seen.append(head)
            head = edges[head][link]
        return seen

    pairs = list(product(range(3), repeat=2))
    count = 0
    for mask in range(1 << len(pairs)):
        stream = [p for j, p in enumerate(pairs) if mask >> j & 1]
        if stream:
            stream.append(stream[0])  # parallel edge, distinct ID
        edges = []
        heads = [[None] * 3 for _ in range(2)]
        for u, v in stream:
            edges.append((u, v, heads[0][u], heads[1][v]))
            heads[0][u] = heads[1][v] = len(edges) - 1
        for side, v in product(range(2), range(3)):
            expected = [j for j, p in enumerate(stream) if p[side] == v]
            assert visit(heads[side][v], side + 2) == expected[::-1]
        count += 1
    for size in range(1, 129):
        indices = [u * (u - 1) // 2 + v for u in range(size) for v in range(u)]
        assert indices == list(range(size * (size - 1) // 2))
    return count


def check_ir():
    # A right link goes to a sibling, not into this subtree.
    first = {1: 2, 2: 3, 5: 6}
    sibling = {2: 4, 4: 5, 6: 7, 7: 8}

    def tree(v):
        yield v
        c = first.get(v)
        while c is not None:
            yield from tree(c)
            c = sibling.get(c)

    assert list(tree(2)) == [2, 3]
    assert list(tree(1)) == list(range(1, 9))
    mem = ["A", "B", "C", "END"]

    def insert(i, op):
        mem.extend([op, mem[i], i + 1])
        mem[i] = len(mem) - 3

    def read():
        pc, path, result = 0, [], []
        while mem[pc] != "END":
            assert pc not in path
            path.append(pc)
            instr = mem[pc]
            if isinstance(instr, int):
                pc = instr
            else:
                if instr != "IGNORE":
                    result.append(instr)
                pc += 1
        return path + [pc], "".join(result)

    insert(1, "X")
    assert read()[1] == "AXBC"
    insert(4, "Y")
    assert read()[1] == "AYXBC"
    mem[5] = "IGNORE"
    assert read() == ([0, 1, 4, 7, 8, 9, 5, 6, 2, 3], "AYXC")


DELETED = object()


def locate(table, key, step):
    m = len(table)
    assert 0 < step < m and gcd(step, m) == 1
    spare = None
    for i in range(m):
        j = (key + i * step) % m
        if table[j] is None:
            return False, spare if spare is not None else j
        if table[j] is DELETED:
            if spare is None:
                spare = j
        elif table[j] == key:
            return True, j
    return False, spare


def check_hash():
    assert {int.from_bytes(bytes([a, b, 32, 32]), "big") % 2048
            for a, b in product(range(97, 123), repeat=2)} == {32}
    assert 2047 == 23 * 89
    count = 0
    for m in range(2, 101):
        for step in range(1, m):
            period = m // gcd(step, m)
            seq = [(6 + i * step) % m for i in range(m)]
            assert len(set(seq)) == len(set(seq[:period])) == period
            assert seq == seq[:period] * gcd(m, step)
            count += 1
    table = [None] * 7
    for key in [6, 13, 20]:
        found, j = locate(table, key, 5)
        assert not found
        table[j] = key
    table[6] = DELETED
    assert locate(table, 13, 5) == (True, 4)
    assert locate(table, 27, 5) == (False, 6)
    assert locate([DELETED] * 7, 1, 5) == (False, 1)
    assert locate(list(range(7)), 7, 5) == (False, None)
    return count


def check_records():
    rows = ["x", "z", "y", "w"]
    fields = {"length": [4, 4, 8, 12], "offset": [0, 4, 8, 16]}
    bindings = {name: [i] for i, name in enumerate(rows)}
    outer = bindings["y"][-1]
    inner = len(rows)
    rows.append("y")
    bindings["y"].append(inner)
    fields["length"].append(4)
    fields["offset"].append(28)
    fields["cost"] = [None] * len(rows)
    assert bindings["y"][-1] == inner
    bindings["y"].pop()
    bindings = {name: list(stack) for name, stack in bindings.items()}
    del fields["cost"]
    assert bindings["y"][-1] == outer
    assert [fields["length"][i] for i in [outer, inner]] == [8, 4]
    assert [fields[col][3] for col in ("length", "offset")] == [12, 16]


if __name__ == "__main__":
    check_ir()
    check_records()
    print(f"OK: {check_sets()} pairs, {check_sparse()} updates, "
          f"{check_graphs()} graphs, {check_hash()} periods, IR and bindings")

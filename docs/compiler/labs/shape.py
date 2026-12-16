"""第 9 章。Python 3.9+，标准库。保留 assert。"""
from functools import lru_cache
from itertools import product, permutations
from collections import Counter


@lru_cache(None)
def shapes(leaves):
    if leaves == 1:
        return (None,)
    return tuple((a, b) for i in range(1, leaves)
                 for a in shapes(i) for b in shapes(leaves-i))


def need(tree):
    if tree is None:
        return 1
    l, r = map(need, tree)
    return max(l, r) + (l == r)


def optimum(tree):
    # 每次出现都分配新编号。前驱集合只表示“两个孩子都必须完成”。
    deps = []

    def index(t):
        children = () if t is None else tuple(index(c) for c in t)
        deps.append(sum(1 << j for j in children))
        return len(deps)-1
    index(tree)
    all_done = (1 << len(deps)) - 1

    @lru_cache(None)
    def solve(done):
        if done == all_done:
            return 1
        # 已完成且尚未被其父消费的值数。
        live = sum((1 if d == 0 else -1) for i, d in enumerate(deps)
                   if done & (1 << i))
        best = len(deps)
        for i, d in enumerate(deps):
            if not done & (1 << i) and d & done == d:
                best = min(best, max(live, solve(done | (1 << i))))
        return best
    return solve(0)


def generate(tree, values, register_count):
    registers = [None] * register_count
    code = []
    def emit(t, start):
        if isinstance(t, str):
            registers[start] = values[t]
            code.append(('read', t, start))
        else:
            op, left, right = t
            swap = label(left) < label(right)
            emit(right if swap else left, start)
            emit(left if swap else right, start+1)
            a, b = (start+1, start) if swap else (start, start+1)
            x, y = registers[a], registers[b]
            registers[start] = {'+': x+y, '-': x-y, '*': x*y}[op]
            code.append((op, a, b, start))

    def label(t):
        if isinstance(t, str):
            return 1
        l, r = label(t[1]), label(t[2])
        return max(l, r) + (l == r)

    emit(tree, 0)
    return registers[0], code


def trees():
    counts = Counter()
    for n in range(1, 8):
        for t in shapes(n):
            assert need(t) == optimum(t)
            counts[need(t)] += 1
    a_tree = ('-', ('*', 'b', 'b'), ('*', '4', ('*', 'a', 'c')))
    b_tree = ('+', 'a', ('-', ('*', 'c', 'd'), 'b'))
    for a, b, c, d in product(range(-2, 3), repeat=4):
        env = dict(zip('abcd4', (a, b, c, d, 4)))
        assert generate(a_tree, env, 3)[0] == b*b-4*(a*c)
        assert generate(b_tree, env, 2)[0] == a+(c*d-b)
    print('shapes by peak:', dict(counts), 'total:', sum(counts.values()))


def addresses():
    count = 0
    for lo, hi in [((10, 1), (12, 3)), ((1, 2), (7, 9)),
                   ((-1, 3, -2), (1, 5, 2)), ((1, 1), (2, 4))]:
        for order in (list(range(len(lo))), list(reversed(range(len(lo))))):
            for w in (1, 4):
                # 枚举实际的存储顺序作为参照，最后一维在 product 中变化最快。
                dims = [range(lo[k], hi[k]+1) for k in order]
                stride, s = 1, {}
                for k in reversed(order):
                    s[k] = stride
                    stride *= hi[k]-lo[k]+1
                b0 = 4096 - w*sum(lo[k]*s[k] for k in order)
                for seq, indices in enumerate(product(*dims)):
                    at = dict(zip(order, indices))
                    poly = b0 + w*sum(at[k]*s[k] for k in order)
                    acc = 0
                    for k in order:
                        acc = acc*len(range(lo[k], hi[k]+1)) + (at[k]-lo[k])
                    assert poly == 4096+w*seq == 4096+w*acc
                    count += 1
    print('addresses:', count)


def nest(n, m, h, fast):
    events = []
    if n <= 0 or m <= 0:
        return events
    omit = fast and n <= 3 and m < h
    for i in range(1, n+1):
        for j in range(1, m+1):
            for col in (j, j+1):
                if not omit and not (1 <= i <= 3 and 1 <= col <= h):
                    return events + [('error', i, col)]
            events.append(('output', i, j))
    return events


def control():
    for n, m, h in product(range(-1, 6), range(-1, 6), range(1, 6)):
        assert nest(n, m, h, True) == nest(n, m, h, False)
    assert nest(1, 3, 3, True)[-1] == ('error', 1, 4)
    for p, q, r in product((False, True), repeat=3):
        seen = []

        def call(name, value):
            seen.append(name)
            return value

        result = call('P', p) or (call('Q', q) and call('R', r))
        expected = ['P'] if p else (['P', 'Q', 'R'] if q else ['P', 'Q'])
        assert result == (p | (q & r)) and seen == expected
    for a, b in product(range(-6, 7), repeat=2):
        for s in (-4, -2, -1, 1, 2, 4):
            count = max(0, 1 + (b-a)//s)
            assert [a+k*s for k in range(count)] == list(range(a, b+(1 if s > 0 else -1), s))
    print('guard branches: 245, short-circuit: 8, trips: 1014')


def switches():
    def binary(keys, x):
        lo, hi = 0, len(keys)
        while lo < hi:
            mid = lo + (hi-lo)//2
            if keys[mid] < x:
                lo = mid+1
            else:
                hi = mid
        return keys[lo] if lo < len(keys) and keys[lo] == x else None

    for keys in [[], [4, 5, 8], [-5, 0, 7], [0, 15, 23, 37, 41, 50, 68, 72, 83, 99]]:
        base = min(keys, default=0)
        table = [None] * (max(keys, default=-1)-base+1)
        for k in keys:
            table[k-base] = k
        for x in range(-8, 103):
            linear = next((k for k in keys if k == x), None)
            jump = table[x-base] if 0 <= x-base < len(table) else None
            assert jump == linear == binary(keys, x)
    prob = {5: 7, 4: 1, 8: 1}
    cost = lambda seq: 3 + sum(pos*prob[k] for pos, k in enumerate(seq, 1))
    assert min(map(cost, permutations(prob))) == 15
    print('switch keys: 444, all orders: 6')


def move(buf, length, s, d, n):
    if not (0 <= s <= length and 0 <= d <= len(buf) and n >= 0
            and n <= length-s and n <= len(buf)-d):
        return False
    steps = range(n-1, -1, -1) if 0 < d-s < n else range(n)
    for j in steps:
        buf[d+j] = buf[s+j]
    return True


def copy_zero(src, cap, check_next=False):
    # check_next 演示图 7.12 左侧，额外检测读到缓冲区之外的情形。
    out = []
    for i, value in enumerate(src):
        if len(out) >= cap:
            return out, 'Lsov'
        out.append(value)
        j = i + int(check_next)
        if j >= len(src):
            return out, 'past source'
        if src[j] == 0:
            return out, 'ok'
    return out, 'past source'


def copies():
    stats = Counter()
    for capacity in range(9):
        for length in range(capacity+1):
            for s, d, n in product(range(-1, capacity+2), repeat=3):
                before = list(range(capacity))
                expected = before.copy()
                valid = 0 <= s <= s+n <= length and 0 <= d <= d+n <= capacity
                if valid:
                    expected[d:d+n] = before[s:s+n]
                got = before.copy()
                assert move(got, length, s, d, n) == valid and got == expected
                stats[valid] += 1
    assert copy_zero(b'AB\0', 3) == ([65, 66, 0], 'ok')
    assert copy_zero(b'AB\0', 3, True) == ([65, 66], 'ok')
    assert copy_zero(b'\0', 1, True)[1] == 'past source'
    assert copy_zero(b'\0', 1) == ([0], 'ok')
    assert copy_zero(b'AB\0', 2) == ([65, 66], 'Lsov')
    assert copy_zero(b'\0', 0) == ([], 'Lsov')
    print('moves accepted/rejected:', stats[True], stats[False])


if __name__ == '__main__':
    trees()
    addresses()
    control()
    switches()
    copies()

"""第 16 章。在树上按类别优化，另一路直接枚举所有推导。"""
from collections import defaultdict, Counter
from itertools import product
from typing import NamedTuple


class Plan(NamedTuple):
    cost: int
    rule: int
    kids: tuple


# 0, 1 是语句列表的包装，不参与单个表达式的匹配。
# 规则号, 产生类别, 树根, 子结点需求, 局部费用
RULES = [
    (2, "S", "store", "RR", 3), (3, "S", "store", "AR", 3),
    (4, "S", "store", "BR", 3), (5, "R", "M", "R", 3),
    (6, "R", "M", "A", 3), (7, "R", "M", "B", 3),
    (8, "R", "+", "RR", 1), (9, "R", "+", "RI", 1),
    (10, "R", "+", "IR", 1), (11, "R", "-", "RR", 1),
    (12, "R", "-", "RI", 1), (13, "R", "-", "IR", 1),
    (14, "R", "*", "RR", 2), (15, "R", "*", "RI", 2),
    (16, "R", "*", "IR", 2), (17, "R", "CON", "", 1),
    (18, "R", "NUM", "", 1), (19, "R", "LAB", "", 4),
    (20, "R", "VAL", "", 0), (21, "A", "+", "RR", 0),
    (22, "B", "+", "RI", 0), (23, "B", "+", "IR", 0),
    (24, "I", "NUM", "", 0),
]


def match(tree, exhaustive=False, rows=None):
    op, *args = tree
    if op in ("CON", "NUM", "LAB", "VAL"):
        args = []
    kids = [match(t, exhaustive, rows) for t in args]
    all_plans = defaultdict(list)
    for num, out, root, need, price in RULES:
        if root != op or len(need) != len(kids):
            continue
        groups = [plans.get(cls, ()) for plans, cls in zip(kids, need)]
        for sub in product(*groups):
            cost = price + sum(p.cost for p in sub)
            all_plans[out].append(Plan(cost, num, sub))
    if rows is not None:
        rows.append({k: [(p.rule, p.cost) for p in ps]
                     for k, ps in all_plans.items()})
    if exhaustive:
        return all_plans
    return {k: [min(ps)] for k, ps in all_plans.items()}


def emit(tree, plan):
    seq = []

    def ins(op, *args):
        name = "r" + str(len(seq) + 1)
        seq.append((op, args, name))
        return name

    def walk(node, p):
        r = p.rule
        children = [walk(t, q) for t, q in zip(node[1:], p.kids)]
        if r in (20, 24):
            return node[1]
        if r in (17, 18):
            return ins("loadI", node[1])
        if r == 19:
            return ins("loadAI", ins("loadI", 1000), node[1])
        if r in (21, 22, 23):
            return tuple(reversed(children)) if r == 23 else tuple(children)
        if r in (2, 3, 4):
            dst, val = children
            addr = (dst,) if r == 2 else dst
            seq.append(({2: "store", 3: "storeAO", 4: "storeAI"}[r],
                        (val, *addr), None))
            return None
        if r in (5, 6, 7):
            addr = tuple(children) if r == 5 else children[0]
            return ins({5: "load", 6: "loadAO", 7: "loadAI"}[r], *addr)
        if r in (10, 13, 16):
            children.reverse()
        return ins({8: "add", 9: "addI", 10: "addI", 11: "sub",
                    12: "subI", 13: "rsubI", 14: "mult", 15: "multI",
                    16: "multI"}[r], *children)

    result = walk(tree, plan)
    return seq, result


def execute(code, registers, memory):
    regs, mem = registers.copy(), memory.copy()
    for op, args, dest in code:
        vals = [regs.get(a, a) for a in args]
        if op == "loadI":
            v = vals[0]
        elif op.startswith("load"):
            v = mem[sum(vals)]
        elif op.startswith("store"):
            mem[sum(vals[1:])] = vals[0]
            continue
        elif op.startswith("add"):
            v = vals[0] + vals[1]
        elif op.startswith("sub"):
            v = vals[0] - vals[1]
        elif op == "rsubI":
            v = vals[1] - vals[0]
        elif op.startswith("mult"):
            v = vals[0] * vals[1]
        else:
            raise AssertionError(op)
        regs[dest] = v
    return regs, mem


def num(x):
    assert 0 <= x <= 31
    return ("NUM", x)


def tests():
    fp = ("VAL", "fp")
    c = ("M", ("+", ("LAB", 8), num(12)))
    b = ("M", ("M", ("-", fp, num(16))))
    tree = ("store", ("+", fp, num(4)), ("-", b, ("*", num(2), c)))
    rows = []
    best = match(tree, rows=rows)["S"][0]
    for i, row in enumerate(rows, 1):
        print(i, row)
    assert len(rows) == 16 and best.cost == 20 and best.rule == 4
    assert sorted(p.cost for p in match(c, True)["R"]) == [7, 8, 8, 9]
    every = match(tree, True)["S"]
    print("tilings:", len(every), Counter(p.cost for p in every))
    assert min(every) == best and len(every) == 64
    code, _ = emit(tree, best)
    assert len(code) == 9
    for op in code:
        print(*op)
    # 窥孔版本保留单独的常量 2。
    peephole = [("loadI", (2,), "two")] + [
        ("mult", ("two", a[0]), dest) if op == "multI" else (op, a, dest)
        for op, a, dest in code]
    checked = 0
    for p in every + [None]:
        seq = emit(tree, p)[0] if p else peephole
        for x, y in product(range(-5, 6), repeat=2):
            mem = {84: 300, 300: x, 1008: 500, 512: y, 104: 71}
            _, after = execute(seq, {"fp": 100}, mem)
            assert after == {**mem, 104: x - 2*y}
            checked += 1
    assert checked == 7865
    print("execution checks:", checked)

    a = ("M", ("+", fp, num(8)))
    rb, rc = ("VAL", "rb"), ("VAL", "rc")
    d = ("M", ("+", ("CON", 1000), num(12)))
    y = ("+", ("*", a, rb), ("*", rc, d))
    w = ("store", ("+", fp, num(12)), ("-", ("*", ("*", a, rb), rc), num(7)))
    for t, label, cost in [(y, "R", 12), (w, "S", 11)]:
        p = match(t)[label][0]
        assert p.cost == cost and p == min(match(t, True)[label])
        seq, result = emit(t, p)
        regs, mem = execute(seq, {"fp": 100, "rb": 3, "rc": 5},
                            {108: 4, 1012: 8})
        assert regs[result] == 52 if result else mem[112] == 53
    for op in ("+", "-", "*"):
        for left in (fp, num(7)):
            for right in (fp, num(3)):
                t = (op, left, right)
                a, b = (100 if x == fp else x[1] for x in (left, right))
                for p in match(t, True)["R"]:
                    seq, result = emit(t, p)
                    assert execute(seq, {"fp": 100}, {})[0][result] == {
                        "+": a + b, "-": a - b, "*": a * b}[op]


if __name__ == "__main__":
    tests()
    print("Chapter 16 checks passed.")

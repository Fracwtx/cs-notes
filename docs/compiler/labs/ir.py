"""第 6 章。纯整数表达式、按位置构图、按入边解释循环。只用标准库。"""
from itertools import product
from operator import add, mul, sub

OPS = {"+": add, "-": sub, "*": mul}


def direct(tree, env):
    if isinstance(tree, tuple):
        op, left, right = tree
        return OPS[op](direct(left, env), direct(right, env))
    return tree if isinstance(tree, int) else env[tree]


def postfix(tree):
    code = []

    def walk(t):
        if isinstance(t, tuple):
            op, left, right = t
            walk(left)
            walk(right)
            code.append(op)
        else:
            code.append(t)

    walk(tree)
    return code


def stack_machine(code, env):
    stack, high = [], 0
    for token in code:
        if token in OPS:
            right = stack.pop()
            left = stack.pop()
            stack.append(OPS[token](left, right))
        else:
            stack.append(direct(token, env))
        high = max(high, len(stack))
    assert len(stack) == 1
    return stack[0], high


def dag(tree):
    # 只处理同一环境下不可变的纯整数树。表的生存期仅为这棵树。
    index, nodes = {}, []

    def visit(t):
        if isinstance(t, tuple):
            op, left, right = t
            key = (op, visit(left), visit(right))
        else:
            key = ("int" if isinstance(t, int) else "var", t)
        if key not in index:
            index[key] = len(nodes)
            nodes.append(key)
        return index[key]

    root = visit(tree)
    return nodes, root


def evaluate_dag(graph, env):
    nodes, root = graph
    values = []
    for node in nodes:
        op = node[0]
        if op in OPS:
            left, right = node[1:]
            assert 0 <= left < len(values) and 0 <= right < len(values)
            result = OPS[op](values[left], values[right])
        else:
            result = direct(node[1], env)
        values.append(result)
    return values[root]


def cfg(code):
    """约定行号从 1 开始，块用首行号命名，0 表示退出。
    op 顺落，br 单目标条件，br2 双目标，goto 直接，ind 间接，ret 返回。
    ind 的参数由调用方给出，必须覆盖所有可能目标。"""
    if not code:
        return [], {}
    n, leaders = len(code), {1}
    counts = {"op": 0, "br": 1, "br2": 2, "goto": 1, "ret": 0}
    for i, (kind, *targets) in enumerate(code, 1):
        if not (bool(targets) if kind == "ind" else counts.get(kind) == len(targets)):
            raise ValueError("错误的转移形式", i, kind)
        if not all(1 <= t <= n for t in targets):
            raise ValueError("目标越界", i, targets)
        leaders.update(targets)
        if kind != "op" and i < n:
            leaders.add(i+1)
    starts = [i for i in range(1, n+1) if i in leaders] + [n+1]
    blocks, edges = [], {}
    for first, limit in zip(starts, starts[1:]):
        blocks.append((first, limit-1))
        kind, *targets = code[limit-2]
        outgoing = set(targets)
        if kind in ("op", "br"):
            outgoing.add(limit if limit <= n else 0)
        if kind == "ret":
            outgoing.add(0)
        edges[first] = outgoing
    return blocks, edges


def loop_ssa(x0, y0):
    if x0 >= 4:                     # P -> J
        return x0, y0
    x1, y1 = x0, y0                 # P -> L
    while True:
        x2 = x1 + 1
        y2 = y1 + x2
        if x2 >= 4:                 # L -> J
            return x2, y2
        x1, y1 = x2, y2             # L -> L，先读后写


def check():
    trees = [
        ("-", "b", ("*", 2, "c")),
        ("+", ("*", "a", 2), ("*", ("*", "a", 2), "b")),
        ("+", ("*", ("-", "x", "y"), ("-", "x", "y")), ("-", "y", "x")),
    ]
    total = 0
    for t, names in zip(trees, ("bc", "ab", "xy")):
        code, graph = postfix(t), dag(t)
        print("后缀", code, "结点", graph[0])
        for pair in product(range(-4, 5), repeat=2):
            env = dict(zip(names, pair))
            assert direct(t, env) == stack_machine(code, env)[0] == evaluate_dag(graph, env)
            total += 1
    assert stack_machine(postfix(trees[0]), {"b": 17, "c": 4}) == (9, 3)
    assert len(dag(trees[1])[0]) == len(dag(trees[2])[0]) == 6
    assert direct(trees[2], {"x": 5, "y": 2}) == 6
    print("三种求值一致", total)
    op, ret = ("op",), ("ret",)
    code = [op, ("br", 7), op, op, op, ("goto", 9), op, op, op, ret]
    blocks, edges = cfg(code)
    print("基本块", blocks, "后继", edges)
    assert blocks == [(1, 2), (3, 6), (7, 8), (9, 10)]
    assert edges == {1: {3, 7}, 3: {9}, 7: {9}, 9: {0}}
    code[1], code[5] = ("br2", 3, 7), ("ind", 7, 9)
    assert cfg(code) == (blocks, {**edges, 3: {7, 9}})
    assert cfg([("goto", 3), op, ret])[1] == {1: {3}, 2: {3}, 3: {0}}
    assert cfg([]) == ([], {})
    assert cfg([("br", 1)])[1] == {1: {0, 1}}
    for bad in [[("goto", 2)], [("ind",)], [("br2", 1)]]:
        try:
            cfg(bad)
        except ValueError:
            continue
        raise AssertionError(bad)
    pairs = list(product(range(-6, 9), range(-8, 9)))
    for x, y in pairs:
        expected = max(x, 4), y + sum(range(x+1, 5))
        assert loop_ssa(x, y) == expected
    print("循环与求和式一致", len(pairs), "边界", loop_ssa(4, 0))
    assert loop_ssa(2, 10) == (4, 17) and loop_ssa(5, 10) == (5, 10)


if __name__ == "__main__":
    check()

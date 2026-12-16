"""第 7 章。依赖同目录 grammar.py，用 Python 3 运行，不加 -O。"""
from itertools import permutations, product
from grammar import Grammar, END


def compile_parser(rules, actions):
    grammar = Grammar(rules)
    assert len(actions) == len(grammar.rules)
    _, table, goto = grammar.lr_table()
    if any(len(entries) != 1 for entries in table.values()):
        raise ValueError("LR(1) conflict")

    def parse(tokens):
        tokens = list(tokens) + [(END, None)]
        states, values, depths = [0], [], []
        pos = 0
        while True:
            kind, payload = tokens[pos]
            entry = table.get((states[-1], kind))
            if not entry:
                raise SyntaxError((pos, kind))
            command, = entry
            if command == 'acc':
                assert pos == len(tokens) - 1 and len(values) == 1
                return values[0], depths
            number = int(command[1:])
            if command[0] == 's':
                states.append(number)
                values.append(payload)
                pos += 1
            else:
                lhs, rhs = grammar.rules[number - 1]
                m = len(rhs)
                args = values[-m:] if m else []
                result = actions[number - 1](*args)
                if m:
                    del values[-m:]
                    del states[-m:]
                states.append(goto[states[-1], lhs])
                values.append(result)
            assert len(states) == len(values) + 1
            depths.append(len(values))
    return parse


def digits():
    left = compile_parser('D -> D d | d', [lambda v, d: 10*v+d, int])
    right = compile_parser('E -> d R\nR -> d R | ε', [
        lambda d, r: d*r[0]+r[1],
        lambda d, r: (10*r[0], d*r[0]+r[1]),
        lambda: (1, 0)])
    for n in range(1, 5):
        for s in product("0123456789", repeat=n):
            tokens = [('d', int(d)) for d in s]
            expected = int(''.join(s))
            assert left(tokens)[0] == right(tokens)[0] == expected
    print('digit strings:', sum(10**n for n in range(1, 5)))


def attributes():
    output = []

    def emit(v):
        output.append(v)
        return v

    def combine(a, b):
        return tuple(x+y for x, y in zip(a, b))

    words = compile_parser("G -> L\nL -> L W | W\nW -> one | two | three", [
        emit, combine, tuple, lambda _: (1, 1, 0, 0),
        lambda _: (2, 0, 1, 0), lambda _: (3, 0, 0, 1)])
    value, _ = words((s, None) for s in "two one two three".split())
    assert output == [(8, 1, 2, 1)] == [value]

    def append(names, comma, name):
        assert comma == ','
        if name in names:
            raise ValueError(name)
        names.append(name)
        return names

    declaration = compile_parser("D -> type L ;\nL -> L , id | id", [
        lambda t, names, semi: {name: t for name in names}, append, lambda x: [x]])
    tokens = [('type', 'int'), ('id', 'x'), (',', ','), ('id', 'y'), (';', ';')]
    assert declaration(tokens)[0] == {'x': 'int', 'y': 'int'}
    for bad, error in [(tokens[:3]+tokens[1:2]+tokens[-1:], ValueError),
                       (tokens[:3]+tokens[-1:], SyntaxError)]:
        try:
            declaration(bad)
        except error:
            continue
        raise AssertionError(bad)
    print("frequencies and declarations:", value, declaration(tokens)[0])


def heights():
    left = compile_parser('E -> E + id | id', [lambda a, op, b: a+b, int])
    right = compile_parser('E -> id + E | id', [lambda a, op, b: a+b, int])
    for n in range(1, 101):
        tokens = [('id', 1)] + [('+', '+'), ('id', 1)] * (n-1)
        x, a = left(tokens)
        y, b = right(tokens)
        assert x == y == n
        assert a == [1, 1] + [2, 3, 1]*(n-1)
        assert b == list(range(1, 2*n)) + list(range(2*n-1, 0, -2))
        assert sum(a) == 6*n-4 and sum(b) == n*(3*n-1)
        if n in (5, 6):
            print(n, 'left', a, 'right', b)


def place(order):
    p, result = 0, []
    for name, size, align in order:
        p += (-p) % align
        result.append((name, p))
        p += size
    return p, result


def optimum(objects):
    count = 1 << len(objects)
    end = [0] + [float('inf')]*(count-1)
    parent = {}
    for mask in range(1, count):
        for i, (_, size, align) in enumerate(objects):
            if mask & (1 << i):
                prev = mask ^ (1 << i)
                start = (end[prev]+align-1)//align * align
                if start + size < end[mask]:
                    end[mask] = start + size
                    parent[mask] = prev, i, start
    mask, result = count-1, []
    while mask:
        mask, i, start = parent[mask]
        result.append((objects[i][0], start))
    return end[-1], result[::-1]


def layout():
    seven = list(zip('abcdefg', [4, 3, 8, 4, 1, 8, 1], [4, 1, 8, 4, 4, 16, 1]))
    for sample in [seven, [('P', 3, 1), ('Q', 1, 4), ('R', 4, 4)],
                   [('X', 6, 6), ('Y', 4, 4), ('Z', 4, 4), ('W', 4, 4)], []]:
        end, solution = optimum(sample)
        by_name = {x[0]: x for x in sample}
        assert sorted(x[0] for x in solution) == sorted(by_name)
        assert place([by_name[name] for name, _ in solution]) == (end, solution)
        assert end == min(place(order)[0] for order in permutations(sample))
        print('layout', end, solution)
    print('alphabetical', place(seven))


def cache_misses(addresses, ways):
    sets, misses = [[] for _ in range(4)], 0
    for x in addresses:
        block = x//64
        group = sets[block % 4]
        if block in group:
            group.remove(block)
        else:
            misses += 1
            if len(group) == ways:
                group.pop(0)
        group.append(block)
    return misses


def main():
    digits()
    attributes()
    heights()
    layout()
    assert [cache_misses([0, y]*3, 1) for y in (256, 320)] == [6, 2]
    assert [cache_misses([0, 256, y]*2, w)
            for y in (512, 576) for w in (1, 2)] == [6, 6, 5, 3]
    print('all checks passed')


if __name__ == '__main__':
    main()

"""第 1 章。python3 timing.py，使用标准库。发射时占用目的寄存器。"""
from itertools import permutations, product

def schedule(order, d=3, serial=False, limit=3):
    cost = dict(a=3,b=3,c=3,d=d,X=1,B=2,C=2,D=2,W=3)
    deps = dict(a='',b='',c='',d='',X='a',B='Xb',C='Bc',D='Cd',W='D')
    ready, starts, live = {}, [], set()
    issue = 1
    for op in order:
        if not set(deps[op]) <= live:
            return None
        start = max([issue] + [ready[k] for k in deps[op]])
        live.difference_update(deps[op])
        if op != 'W':
            live.add(op)
        if len(live)>limit:
            return None
        ready[op] = start+cost[op]
        starts.append(start)
        issue = ready[op] if serial else start+1
    return starts,ready['W']-1

def best(d, limit):
    # X,B,C,D,W 顺序固定，四个装入可以插进不同空隙。
    from itertools import combinations
    answers=[]
    for slots in combinations(range(8),4):
        for loads in permutations('abcd'):
            chain=iter('XBCDW')
            lo=iter(loads)
            order=''.join(next(lo) if i in slots else next(chain) for i in range(9))
            result=schedule(order,d,limit=limit)
            if result:
                answers.append((result[1],order,result[0]))
    return min(answers)

if __name__=='__main__':
    left, right = 'aXbBcCdDW','abcXBdCDW'
    for actual,expected in [(schedule(left,serial=True),22),
                            (schedule(left),20),(schedule(right),13),
                            (schedule(right,5),15)]:
        print(actual)
        assert actual[1]==expected
    for d,limit,cycles in [(3,3,13),(5,3,15),(5,4,14)]:
        result=best(d,limit)
        print(d,limit,result)
        assert result[0]==cycles
    for b,c in product([0,1,3,2**32-1],repeat=2):
        old=new=1
        mask=2**32-1
        t=(2*b*c)&mask
        for value in [7,13,2**32-1,0]:
            old=(old*2*b*c*value)&mask
            new=(new*value*t)&mask
            assert old==new

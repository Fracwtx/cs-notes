"""第 2 章的独立测试。整数函数与 Markdown 中的示例一致。"""
from itertools import product
import re

def unsigned(word):
    S, Z, P, dead = range(4)
    step = ((Z, P, dead), (dead, dead, dead),
            (P, P, dead), (dead, dead, dead))
    q = S
    for ch in word:
        col = 0 if ch == "0" else 1 if "1" <= ch <= "9" else 2
        q = step[q][col]
        if q == dead:
            return False
    return q in (Z, P)

def words(chars, n):
    for k in range(n+1):
        for a in product(chars, repeat=k):
            yield ''.join(a)

def conjunction(w):
    ones, zeros=0,0
    for x in w:
        if ones<3:
            ones=ones+1 if x=='1' else 0
        if zeros<2:
            zeros=zeros+1 if x=='0' else 0
    return ones==3 and zeros<2

def test():
    n=0
    for w in words('012x',6):
        assert unsigned(w)==bool(re.fullmatch('0|[1-9][0-9]*',w))
        n+=1
    for w in words('01',10):
        assert conjunction(w)==('111' in w and '00' not in w)
        assert bool(re.fullmatch('1*(01*01*)*|0*(10*10*)*',w))==(w.count('0')%2==0 or w.count('1')%2==0)
        n+=1
    for w in words('ab',8):
        assert bool(re.fullmatch('(b+a)*b*',w))==(not w.startswith('a') and 'aa' not in w)
        n+=1
    for w in words('*/x',9):
        expected=len(w)>=4 and w[:2]=='/*' and w.find('*/',2)==len(w)-2
        assert bool(re.fullmatch(r'/\*([^*]|\*+[^*/])*\*+/',w))==expected,w
        n+=1
    r='r([0-9]|[0-2][0-9]|3[01])'
    spellings={'r'+w for w in words('0123456789',3) if re.fullmatch(r,'r'+w)}
    assert spellings=={'r'+str(i) for i in range(32)}|{'r0'+str(i) for i in range(10)}
    print(n, 'strings checked;',len(spellings),'register spellings')

if __name__=='__main__':
    test()

"""把第 1 章的赋值送过第 3、4、5 章的算法。无参数运行示例及测试。
例如 python3 frontend.py 'a = (a + 2)*b;' --trace
"""
import argparse
import sys
from string import ascii_letters, digits
sys.dont_write_bytecode = True
from grammar import Grammar, EXPR
from scanner import Thompson, subset, minimize, scan


def build_scanner():
    # Thompson.parse 的几个元字符这里也要按字面识别，因此直接建表达式树。
    def char(c):
        return ('char', c)

    def either(chars):
        t = char(chars[0])
        for c in chars[1:]:
            t = ('alt',t,char(c))
        return t

    def repeat(t):
        return ('star',t)

    def concat(*ts):
        return ('seq',ts)

    word = concat(either(ascii_letters+'_'),repeat(either(ascii_letters+digits+'_')))
    number = ('alt',char('0'),concat(either(digits[1:]),repeat(either(digits))))
    blank = either(' \t\r\n')
    rules = [('id',word),('num',number),('ws',concat(blank,repeat(blank)))]
    rules.extend((x,char(x)) for x in '=;+-*/()')
    builder = Thompson()
    root = builder.vertex()
    tags = {}
    for i, (_, tree) in enumerate(rules):
        a,b = builder.emit(tree)
        builder.link(root,a)
        tags[b]=i
    alphabet = sorted({c for _,c in builder.edge if c is not None})
    machine, _ = subset(builder.edge,alphabet,[root],tags)
    return minimize(machine),[x for x,_ in rules]


class FrontEnd:
    def __init__(self):
        self.machine, self.names = build_scanner()
        self.g = Grammar('S -> id = E ;\n'+EXPR)
        self.bottom = Grammar('''S -> id = E ;
E -> E + T | E - T | T
T -> T * F | T / F | F
F -> ( E ) | num | id''')
        self.table = self.g.ll_table()

    def process(self, s, trace=False):
        raw, _ = scan(self.machine, s)
        tokens = [(self.names[t],w,a,b) for t,w,a,b in raw if self.names[t]!='ws']
        sentence = ' '.join(t for t,_,_,_ in tokens)
        ok = self.g.ll(sentence,trace)
        if ok != self.bottom.lr(sentence,trace):
            raise AssertionError('两种文法判断不一致')
        if not ok:
            self.diagnose(tokens+[('eof','',len(s),len(s))])
        return tokens

    def diagnose(self,tokens):
        """沿 LL 栈找第一处失败，列出非空表格的列。"""
        stack = ['eof',self.g.goal]
        i=0
        while stack:
            x=stack.pop()
            t,w,a,_=tokens[i]
            if x in self.g.nt:
                cell=self.table.get((x,t))
                if cell:
                    rule,=cell
                    stack.extend(reversed(self.g.rules[rule-1][1]))
                    continue
                expected=sorted(c for y,c in self.table if y==x)
            elif x==t:
                i+=1
                continue
            else:
                expected=[x]
            raise SyntaxError(f'语法错误，位置 {a}，遇到 {w or "eof"}，期望 {" 或 ".join(expected)}')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('line',nargs='?',default=None)
    parser.add_argument('--trace',action='store_true')
    args=parser.parse_args()
    front=FrontEnd()
    if args.line is None:
        for line,expected in [
            ('a = a * 2 * b * c * d;',None),('x_1=(12+30)/2;',None),
            ('a=2*;', SyntaxError),('a=@;',ValueError),('a=03;',SyntaxError),
            ('a=a-2-3;',None),('a=(1;',SyntaxError),('',SyntaxError),
            ('a=z;',None),('a=2; b=3;',SyntaxError)]:
            try:
                result=front.process(line,args.trace)
            except (SyntaxError,ValueError) as e:
                print(repr(line),e)
                assert type(e) is expected
            else:
                print(repr(line),'接受',result)
                assert expected is None
    else:
        try:
            print(front.process(args.line,args.trace))
        except (SyntaxError,ValueError) as e:
            print(e,file=sys.stderr)
            sys.exit(1)

def load(p): return open(p,encoding="utf8").read()
def save(p,s): open(p,"w",encoding="utf8",newline="\n").write(s)
def sub(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a); return s.replace(a,b)
def cut(s,a,b,new):
    i=s.index(a);j=s.index(b,i); return s[:i]+new+s[j:]

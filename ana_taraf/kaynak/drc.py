import pcbnew,sys,re,collections
f=sys.argv[1]; b=pcbnew.LoadBoard(f); pcbnew.WriteDRCReport(b,'build/drc.rpt',pcbnew.EDA_UNITS_MILLIMETRES,True)
t=open('build/drc.rpt').read(); print(*re.findall(r'\*\* Found.*',t),sep='\n')
B=re.split(r'\n(?=\[)',t); c=collections.Counter(re.match(r'\[(\w+)',x)[1] for x in B[1:]); print(c)
skip=set(sys.argv[2:])
for x in B[1:]:
    k=re.match(r'\[(\w+)',x)[1]
    if k not in skip: print(re.sub(r'\n\s+(Rule|Local|board).*','',x.split('\n**')[0].strip()).replace('\n',' | '))

import sys
t=open(sys.argv[1]).read()
for k in sys.argv[2:]:
    i=t.find(k)
    n=1500
    if ':' in k and k.split(':')[-1].isdigit(): pass
    print('>>',k, t[i:i+n] if i>=0 else 'NOT FOUND'); print()

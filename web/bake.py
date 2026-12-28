import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from light import *;import sys;s=Scene()
quick='quick' in sys.argv   # quick = rough light for a first look
for b in map(int,sys.argv[1]):s.bake(b,([10,18,90] if quick else [24,40,200]) if b==0 else ([8,14,56] if quick else [24,32,110]),8 if quick else 16);print('done',b,flush=True)

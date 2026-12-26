import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from light import *;import sys;s=Scene()
for b in map(int,sys.argv[1]):s.bake(b,[24,40,200] if b==0 else [24,32,110],16);print('done',b,flush=True)

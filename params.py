import json
from pathlib import Path
params=json.load(open('upstream/params.json'))['params']
presets=json.load(open('upstream/presets.json'))['presets']
params.append(dict(key='preset',name='Preset',options=[p['name'] for p in presets],default=presets[0]['name']))
# Retired MPC feedback slot. PATCH + Ext Vol regulate the loop.
params[48]=dict(key='pitch',name='Pitch Bend',min=-1,max=1,default=0)
pages=[('Performance', [72, 1, 2, 0, 32, 33, 49, 41]),
 ('Oscillators', [9, 10, 11, 13, 12, 14, 16, 15]),
 ('Mixer', [17, 18, 21, 22, 26, 27, 23, 24]),
 ('Filter', [28, 29, 30, 31, 34, 58, 35, 36]),
 ('Contours', [44, 5, 37, 45, 38, 39, 40, 50]),
 ('Controllers', [4, 48, 71, 47, 7, 6, 8, 46]),
 ('Feedback', [19, 20, 59, 70, 25, 43, 42, 51]),
 ('Stereo', [53, 54, 55, 57, 56, 3])]
ids=[i for _,row in pages for i in row]
assert len(ids)==len(set(ids)) and set(ids)==set(range(73))-{52,*range(60,70)}
def spec(i):
 p=params[i];opts=p.get('options',[])
 lo,hi=(0,len(opts)-1) if opts else (p['min'],p['max'])
 return lo,hi,opts
def norm(i,p):
 lo,hi,opts=spec(i)
 x=p.get(params[i]['key'],params[i]['default'])
 if isinstance(x,str): x=opts.index(x)
 return (x-lo)/(hi-lo)
if __name__=='__main__':
 with open('src/bank.rs','w') as f:
  print('const N:usize=',len(ids),';\nstatic SPECS:[Spec;N]=[',file=f)
  for i in ids:
   lo,hi,opts=spec(i)
   print('Spec{key:"%s",name:"%s",lo:%f,hi:%f,options:&%s},'%(params[i]['key'],params[i]['name'],lo,hi,json.dumps(opts)),file=f)
  print('];\nstatic BANK:[[f64;N];19]=[',file=f)
  for j,p in enumerate(presets):
   print([j/18]+[norm(i,p['values']) for i in ids[1:]],',',file=f)
  print('];',file=f)

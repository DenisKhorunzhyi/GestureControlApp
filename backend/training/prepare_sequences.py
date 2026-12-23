import argparse, numpy as np
p=argparse.ArgumentParser(); p.add_argument('--landmarks',required=True); p.add_argument('--out',required=True); p.add_argument('--seq',type=int,default=24); a=p.parse_args(); d=np.load(a.landmarks); xs=[]; ys=[]
for label,frames in zip(d['labels'],d['samples']):
 frames=np.asarray(frames,dtype=np.float32);
 for i in range(0,max(1,len(frames)-a.seq+1),max(1,a.seq//2)):
  s=frames[i:i+a.seq]
  if len(s)==a.seq: xs.append(s.reshape(a.seq,63)); ys.append(label)
np.savez_compressed(a.out,x=np.asarray(xs),y=np.asarray(ys))

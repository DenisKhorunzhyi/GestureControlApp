import argparse, json, numpy as np, torch
from pathlib import Path
from sklearn.metrics import classification_report
from torch.utils.data import TensorDataset,DataLoader
from training.model import GestureGRU
p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--out',default='/app/models/gesture.onnx'); p.add_argument('--epochs',type=int,default=15); a=p.parse_args()
d=np.load(a.data); x=torch.tensor(d['x'],dtype=torch.float32); y=torch.tensor(d['y'],dtype=torch.long); dl=DataLoader(TensorDataset(x,y),batch_size=64,shuffle=True); m=GestureGRU(); opt=torch.optim.AdamW(m.parameters(),lr=1e-3); loss=torch.nn.CrossEntropyLoss()
for _ in range(a.epochs):
 for xb,yb in dl: opt.zero_grad(); l=loss(m(xb),yb); l.backward(); opt.step()
m.eval(); pred=m(x).argmax(1).numpy(); print(classification_report(y.numpy(),pred)); Path(a.out).parent.mkdir(parents=True,exist_ok=True); torch.onnx.export(m,x[:1],a.out,input_names=['landmarks'],output_names=['logits'],dynamic_axes={'landmarks':{0:'batch'}},opset_version=17)

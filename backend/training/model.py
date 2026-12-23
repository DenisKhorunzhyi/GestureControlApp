import torch
from torch import nn
class GestureGRU(nn.Module):
    def __init__(self,input_size=63,hidden=96,classes=7): super().__init__(); self.gru=nn.GRU(input_size,hidden,2,batch_first=True,dropout=.15); self.fc=nn.Sequential(nn.LayerNorm(hidden),nn.Linear(hidden,classes))
    def forward(self,x): y,_=self.gru(x); return self.fc(y[:,-1])

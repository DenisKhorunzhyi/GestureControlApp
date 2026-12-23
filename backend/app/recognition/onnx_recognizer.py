from pathlib import Path
import numpy as np
try: import onnxruntime as ort
except Exception: ort=None
LABELS=["NO_GESTURE","STOP","OK","LEFT","RIGHT","UP","DOWN"]
class OnnxRecognizer:
    def __init__(self,path):
        if not ort or not Path(path).exists(): raise FileNotFoundError(path)
        self.session=ort.InferenceSession(path,providers=["CPUExecutionProvider"]); self.buf=[]
        shape=self.session.get_inputs()[0].shape; self.seq_len=shape[1] if isinstance(shape[1],int) else 24
    def predict(self,lm):
        a=np.asarray(lm,dtype=np.float32); wrist=a[0].copy(); a-=wrist; scale=max(np.linalg.norm(a[:,:2],axis=1).max(),1e-6); a/=scale; self.buf.append(a.flatten()); self.buf=self.buf[-self.seq_len:]
        if len(self.buf)<self.seq_len:return {"gesture":"NO_GESTURE","confidence":0,"stable":False,"emit":False}
        x=np.asarray([self.buf],dtype=np.float32); out=self.session.run(None,{self.session.get_inputs()[0].name:x})[0][0]; e=np.exp(out-out.max()); p=e/e.sum(); i=int(p.argmax()); return {"gesture":LABELS[i],"confidence":float(p[i]),"stable":True,"emit":LABELS[i]!="NO_GESTURE"}

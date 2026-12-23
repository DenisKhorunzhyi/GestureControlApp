import csv, io, os, platform, time
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .db import *
from .recognition.baseline import BaselineRecognizer
from .services import summarize_events, score_experiment

app=FastAPI(title="GestureControl Laboratory API",version="2.0.0",description="Realtime gesture recognition and research API")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
@app.on_event("startup")
def startup(): init_db()

class SessionIn(BaseModel): mode:str="baseline"; camera_label:str|None=None
class ExperimentIn(BaseModel): name:str="Gesture benchmark"; protocol:list[str]=Field(default_factory=lambda:["STOP","OK","LEFT","RIGHT","UP","DOWN"]*2)
class AttemptIn(BaseModel): expected:str; predicted:str; confidence:float=0; latency_ms:float=0

DEFAULT={"confidence_threshold":.70,"smoothing_window":3,"cooldown_ms":300,"movement_threshold":.075,"mirror_camera":True,"show_landmarks":True,"privacy":{"store_raw_frames":False,"store_landmarks":False}}
TRAINING={"configured":True,"state":"idle","progress":0,"stage":"Ready","datasets":{"jester":{"ready":False,"classes":6},"hagrid":{"ready":False,"classes":3}},"last_run":None}
DATASETS=[
 {"id":"jester","name":"20BN-Jester","kind":"video","purpose":"Dynamic gestures","classes":["Swiping Left","Swiping Right","Swiping Up","Swiping Down","Stop Sign","No gesture"],"samples":"148,092 clips","status":"not_configured"},
 {"id":"hagrid","name":"HaGRIDv2","kind":"image","purpose":"Static gestures","classes":["ok","stop","no_gesture"],"samples":"1M+ images","status":"not_configured"}
]

@app.get("/api/health")
def health(): return {"status":"ok","service":"gesturecontrol","version":"2.0.0","database":DATABASE_URL.split(':')[0]}
@app.get("/api/diagnostics")
def diagnostics(): return {"python":platform.python_version(),"platform":platform.system(),"onnx_model":os.path.exists("models/gesture.onnx"),"database":"connected","websocket":"available","raw_frame_storage":False}
@app.post("/api/sessions")
def create_session(x:SessionIn):
    with SessionLocal() as db:
        s=RecognitionSession(mode=x.mode,camera_label=x.camera_label);db.add(s);db.commit();return {"id":s.id,"started_at":s.started_at,"mode":s.mode}
@app.get("/api/sessions")
def sessions():
    with SessionLocal() as db:
        rows=db.query(RecognitionSession).order_by(RecognitionSession.id.desc()).limit(200).all()
        return [{"id":s.id,"started_at":s.started_at,"ended_at":s.ended_at,"mode":s.mode,"camera_label":s.camera_label,"avg_fps":s.avg_fps,"avg_latency_ms":s.avg_latency_ms,"events":db.query(RecognitionEvent).filter_by(session_id=s.id).count()} for s in rows]
@app.get("/api/sessions/{sid}")
def session_detail(sid:int):
    with SessionLocal() as db:
        s=db.get(RecognitionSession,sid)
        if not s: raise HTTPException(404,"Session not found")
        ev=db.query(RecognitionEvent).filter_by(session_id=sid).order_by(RecognitionEvent.id).all()
        rows=[{"gesture":e.gesture,"confidence":e.confidence,"latency_ms":e.latency_ms,"timestamp":e.timestamp} for e in ev]
        return {"session":{"id":s.id,"started_at":s.started_at,"ended_at":s.ended_at,"mode":s.mode,"camera_label":s.camera_label},"events":rows,"summary":summarize_events(rows)}
@app.post("/api/sessions/{sid}/finish")
def finish(sid:int):
    with SessionLocal() as db:
        s=db.get(RecognitionSession,sid)
        if not s: raise HTTPException(404,"Session not found")
        s.ended_at=datetime.utcnow();db.commit();return {"ok":True}
@app.get("/api/sessions/{sid}/export.csv")
def export_session(sid:int):
    with SessionLocal() as db:
        ev=db.query(RecognitionEvent).filter_by(session_id=sid).order_by(RecognitionEvent.id).all()
        out=io.StringIO();w=csv.writer(out);w.writerow(["timestamp","gesture","confidence","latency_ms"])
        for e in ev:w.writerow([e.timestamp.isoformat(),e.gesture,e.confidence,e.latency_ms])
        return Response(out.getvalue(),media_type="text/csv",headers={"Content-Disposition":f'attachment; filename="session-{sid}.csv"'})
@app.get("/api/analytics/overview")
def analytics():
    with SessionLocal() as db:
        ss=db.query(RecognitionSession).all(); ev=db.query(RecognitionEvent).all()
        rows=[{"gesture":e.gesture,"confidence":e.confidence,"latency_ms":e.latency_ms} for e in ev]; summary=summarize_events(rows)
        return {**summary,"sessions":len(ss),"completed_sessions":sum(bool(s.ended_at) for s in ss),"active_model":"Baseline heuristic","privacy":"landmarks-only"}

@app.get("/api/models")
def models():
    with SessionLocal() as db:
        rows=db.query(ModelRegistry).all()
        return [{"id":m.id,"name":m.name,"version":m.version,"format":m.format,"path":m.path,"active":m.active,"metrics":m.metrics_json,"labels":m.labels_json,"created_at":m.created_at} for m in rows]
@app.post("/api/models/{mid}/activate")
def activate(mid:int):
    with SessionLocal() as db:
        target=db.get(ModelRegistry,mid)
        if not target: raise HTTPException(404,"Model not found")
        for m in db.query(ModelRegistry).all():m.active=m.id==mid
        db.commit();return {"ok":True,"active":mid}
@app.get("/api/settings")
def get_settings(): return DEFAULT
@app.put("/api/settings")
def put_settings(data:dict): DEFAULT.update(data);return DEFAULT
@app.get("/api/training/status")
def training_status(): return TRAINING
@app.get("/api/datasets")
def datasets(): return DATASETS

@app.post("/api/experiments")
def create_experiment(x:ExperimentIn):
    with SessionLocal() as db:
        r=ExperimentRun(name=x.name,protocol_json=x.protocol);db.add(r);db.commit();return {"id":r.id,"name":r.name,"protocol":r.protocol_json,"started_at":r.started_at}
@app.post("/api/experiments/{eid}/attempts")
def add_attempt(eid:int,x:AttemptIn):
    with SessionLocal() as db:
        if not db.get(ExperimentRun,eid):raise HTTPException(404,"Experiment not found")
        a=ExperimentAttempt(experiment_id=eid,expected=x.expected,predicted=x.predicted,confidence=x.confidence,latency_ms=x.latency_ms);db.add(a);db.commit();return {"id":a.id,"correct":x.expected==x.predicted}
@app.post("/api/experiments/{eid}/finish")
def finish_experiment(eid:int):
    with SessionLocal() as db:
        r=db.get(ExperimentRun,eid)
        if not r:raise HTTPException(404,"Experiment not found")
        aa=db.query(ExperimentAttempt).filter_by(experiment_id=eid).all(); score=score_experiment([(a.expected,a.predicted) for a in aa]);r.results_json=score;r.ended_at=datetime.utcnow();db.commit();return score
@app.get("/api/experiments")
def experiments():
    with SessionLocal() as db:
        return [{"id":r.id,"name":r.name,"started_at":r.started_at,"ended_at":r.ended_at,"results":r.results_json} for r in db.query(ExperimentRun).order_by(ExperimentRun.id.desc()).limit(100).all()]

@app.websocket("/ws/recognition/{sid}")
async def ws(ws:WebSocket,sid:int):
    await ws.accept();recognizers={}
    try:
        while True:
            msg=await ws.receive_json();t=time.perf_counter();lm=msg.get("landmarks",[]);hand=msg.get("handedness","Unknown")
            r=recognizers.setdefault(hand, BaselineRecognizer(movement_threshold=DEFAULT["movement_threshold"],smoothing=DEFAULT["smoothing_window"],cooldown=DEFAULT["cooldown_ms"]/1000))
            pred=r.predict(lm) if len(lm)==21 else {"gesture":"NO_GESTURE","confidence":0,"stable":False,"emit":False}
            lat=(time.perf_counter()-t)*1000
            if pred["emit"] and pred["confidence"]>=DEFAULT["confidence_threshold"]:
                with SessionLocal() as db:db.add(RecognitionEvent(session_id=sid,gesture=pred["gesture"],confidence=pred["confidence"],latency_ms=lat));db.commit()
            await ws.send_json({"type":"prediction",**{k:v for k,v in pred.items() if k!='emit'},"emitted":bool(pred["emit"] and pred["confidence"]>=DEFAULT["confidence_threshold"]),"latency_ms":round(lat,3),"handedness":hand})
    except WebSocketDisconnect:pass

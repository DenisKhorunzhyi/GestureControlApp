from app.services import summarize_events, score_experiment

def test_summarize_events():
    rows=[{"gesture":"LEFT","confidence":.8,"latency_ms":4},{"gesture":"LEFT","confidence":1,"latency_ms":6},{"gesture":"OK","confidence":.7,"latency_ms":5}]
    s=summarize_events(rows)
    assert s["total_events"]==3
    assert s["gesture_counts"]["LEFT"]==2
    assert s["avg_confidence"]==0.833
    assert s["avg_latency_ms"]==5.0

def test_score_experiment():
    s=score_experiment([("LEFT","LEFT"),("RIGHT","LEFT"),("OK","OK")])
    assert s["attempts"]==3
    assert s["correct"]==2
    assert s["accuracy"]==0.667
    assert s["matrix"]["RIGHT"]["LEFT"]==1

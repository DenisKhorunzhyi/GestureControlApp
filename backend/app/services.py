from collections import Counter, defaultdict
from statistics import mean

def summarize_events(rows):
    rows=list(rows)
    counts=Counter(r["gesture"] for r in rows)
    return {
        "total_events":len(rows),
        "gesture_counts":dict(counts),
        "avg_confidence":round(mean([float(r["confidence"]) for r in rows]),3) if rows else 0,
        "avg_latency_ms":round(mean([float(r["latency_ms"]) for r in rows]),3) if rows else 0,
    }

def score_experiment(pairs):
    matrix=defaultdict(lambda:defaultdict(int)); correct=0
    pairs=list(pairs)
    for expected,predicted in pairs:
        matrix[expected][predicted]+=1
        correct+=expected==predicted
    return {"attempts":len(pairs),"correct":correct,"accuracy":round(correct/len(pairs),3) if pairs else 0,"matrix":{k:dict(v) for k,v in matrix.items()}}

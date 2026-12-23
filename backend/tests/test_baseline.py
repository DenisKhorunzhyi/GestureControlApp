from app.recognition.baseline import BaselineRecognizer
def hand():
    p=[[.5,.8,0] for _ in range(21)]
    for t,pip in zip([8,12,16,20],[6,10,14,18]): p[t][1]=.2; p[pip][1]=.5
    p[3]=[.45,.6,0]; p[4]=[.35,.55,0]
    return p
def test_stop(): assert BaselineRecognizer()._static(hand())[0]=="STOP"
def test_invalid(): assert BaselineRecognizer()._static([])[0]=="NO_GESTURE"

def shifted(base, dx=0.0, dy=0.0):
    return [[x + dx, y + dy, z] for x, y, z in base]


def test_swipe_detected_within_five_samples():
    recognizer = BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=.25)
    base = hand()
    seen = []
    for dx in [0.0, .025, .05, .08, .11]:
        seen.append(recognizer.predict(shifted(base, dx=dx))["gesture"])
    assert "RIGHT" in seen

def test_fast_swipe_emits_without_waiting_for_long_smoothing_window():
    recognizer = BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=.25)
    base = hand()
    results = [recognizer.predict(shifted(base, dx=dx)) for dx in [0.0, .025, .05, .08, .11]]
    assert any(item["gesture"] == "RIGHT" and item["emit"] for item in results)


def test_held_stop_emits_only_once():
    recognizer = BaselineRecognizer(smoothing=3, cooldown=0)
    results = [recognizer.predict(hand()) for _ in range(8)]
    assert sum(item["emit"] for item in results) == 1

def pose(extended=(), thumb=False):
    p=[[.5,.72,0] for _ in range(21)]
    # MCP/PIP/TIP geometry for four fingers
    for tip,pip in zip([8,12,16,20],[6,10,14,18]):
        p[pip]=[.5,.50,0]; p[tip]=[.5,.66,0]
    for finger in extended:
        tip,pip={1:(8,6),2:(12,10),3:(16,14),4:(20,18)}[finger]
        p[tip]=[.5,.24,0]; p[pip]=[.5,.48,0]
    p[3]=[.46,.60,0]; p[4]=[.34 if thumb else .45,.56,0]
    return p

def test_fist_static():
    assert BaselineRecognizer()._static(pose())[0] == 'FIST'

def test_point_static():
    assert BaselineRecognizer()._static(pose((1,)))[0] == 'POINT'

def test_victory_static():
    assert BaselineRecognizer()._static(pose((1,2)))[0] == 'VICTORY'

def test_thumb_up_static():
    p=pose(); p[2]=[.46,.58,0]; p[4]=[.45,.25,0]; p[3]=[.45,.52,0]
    assert BaselineRecognizer()._static(p)[0] == 'THUMBS_UP'

def rotate(points, angle):
    import math
    c,s=math.cos(angle),math.sin(angle)
    out=[]
    for x,y,z in points:
        dx,dy=x-.5,y-.5
        out.append([.5+dx*c-dy*s,.5+dx*s+dy*c,z])
    return out

def test_stop_is_rotation_invariant():
    # A real hand can be tilted/sideways; recognition must not depend on tip Y.
    for angle in (.7, 1.35, -1.0):
        assert BaselineRecognizer()._static(rotate(hand(), angle))[0] == 'STOP'

def test_point_is_rotation_invariant():
    for angle in (.8, -1.1):
        assert BaselineRecognizer()._static(rotate(pose((1,)), angle))[0] == 'POINT'

def test_non_open_hand_motion_does_not_trigger_arrow():
    r=BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
    base=pose()  # fist
    results=[r.predict(shifted(base, dx=dx)) for dx in [0,.03,.06,.09,.12]]
    assert not any(x['gesture'] in {'LEFT','RIGHT','UP','DOWN'} for x in results)

def test_relaxed_point_with_slightly_bent_index_is_still_point():
    p = pose((1,))
    p[8] = [.64, .30, 0]
    assert BaselineRecognizer()._static(p)[0] == 'POINT'

def test_relaxed_victory_with_slightly_bent_fingers_is_still_victory():
    p = pose((1,2))
    p[8] = [.62, .29, 0]
    p[12] = [.42, .28, 0]
    assert BaselineRecognizer()._static(p)[0] == 'VICTORY'

def test_open_palm_jitter_stays_stop_not_direction():
    r=BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
    base=hand()
    results=[]
    for dx,dy in [(0,0),(.012,.010),(.018,.022),(.010,.030),(.020,.038),(.016,.032)]:
        results.append(r.predict(shifted(base, dx=dx, dy=dy)))
    assert not any(x['gesture'] in {'LEFT','RIGHT','UP','DOWN'} for x in results)
    assert any(x['gesture']=='STOP' and x['stable'] for x in results)


def test_slow_open_palm_drift_does_not_become_swipe():
    r=BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
    base=hand()
    results=[r.predict(shifted(base, dy=dy)) for dy in [0,.015,.030,.045,.060,.075]]
    assert not any(x['gesture']=='DOWN' and x['stable'] for x in results)

def test_diagonal_open_palm_motion_does_not_choose_random_axis():
    r=BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
    base=hand()
    results=[r.predict(shifted(base, dx=d, dy=d*.92)) for d in [0,.025,.05,.08,.11]]
    assert not any(x['gesture'] in {'LEFT','RIGHT','UP','DOWN'} and x['stable'] for x in results)

def test_deliberate_up_swipe_is_detected():
    r=BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
    base=hand()
    results=[r.predict(shifted(base, dy=-d)) for d in [0,.025,.05,.08,.11]]
    assert any(x['gesture']=='UP' and x['stable'] for x in results)

def test_back_and_forth_motion_is_not_a_swipe():
    r=BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
    base=hand()
    results=[r.predict(shifted(base, dx=d)) for d in [0,.04,.075,.045,.09,.05]]
    assert not any(x['gesture'] in {'LEFT','RIGHT','UP','DOWN'} and x['stable'] for x in results)

def test_curled_thumb_fist_is_not_thumbs_up():
    p = pose()
    # Curled thumb can sit visually above its MCP in a fist; that alone must
    # not turn the pose into THUMBS_UP.
    p[1] = [.43, .62, 0]
    p[2] = [.44, .58, 0]
    p[3] = [.46, .52, 0]
    p[4] = [.47, .46, 0]
    assert BaselineRecognizer()._static(p)[0] == 'FIST'


def test_all_four_deliberate_swipe_directions_are_detected():
    cases = [
        ('RIGHT', 'x', 1), ('LEFT', 'x', -1),
        ('DOWN', 'y', 1), ('UP', 'y', -1),
    ]
    for expected, axis, sign in cases:
        r = BaselineRecognizer(movement_threshold=.07, smoothing=3, cooldown=0)
        base = hand()
        results = []
        for d in [0, .025, .05, .08, .11]:
            kwargs = {'dx': sign*d} if axis == 'x' else {'dy': sign*d}
            results.append(r.predict(shifted(base, **kwargs)))
        assert any(x['gesture'] == expected and x['stable'] for x in results), expected

def test_natural_thumb_up_is_not_swallowed_by_fist():
    p=pose()
    # More realistic thumb-up: thumb MCP/CMC stay near the palm while the
    # IP/tip form a straight ray. This should not require an exaggerated gap.
    p[1]=[.44,.61,0]; p[2]=[.43,.55,0]; p[3]=[.43,.43,0]; p[4]=[.43,.27,0]
    assert BaselineRecognizer()._static(p)[0] == 'THUMBS_UP'


def test_ambiguous_closed_shape_is_not_automatically_fist():
    p=pose()
    # Fingertips are neither straight nor tightly curled into the palm.
    for tip in [8,12,16,20]:
        p[tip]=[.70,.58,0]
    assert BaselineRecognizer()._static(p)[0] == 'NO_GESTURE'

def test_realistic_thumb_down_with_short_distal_phalanx_is_not_fist():
    p=pose()
    # Real-camera-like thumb-down: distal phalanx is naturally shorter than
    # the proximal one. The previous classifier incorrectly required the
    # distal segment to be 15% longer and therefore fell through to FIST.
    p[1]=[.58,.60,0]; p[2]=[.60,.58,0]; p[3]=[.61,.72,0]; p[4]=[.62,.82,0]
    assert BaselineRecognizer()._static(p)[0] == 'THUMBS_DOWN'


def test_extended_thumb_blocks_fist_fallback():
    p=pose()
    p[1]=[.42,.61,0]; p[2]=[.43,.56,0]; p[3]=[.43,.43,0]; p[4]=[.43,.31,0]
    gesture = BaselineRecognizer()._static(p)[0]
    assert gesture != 'FIST'


def test_real_camera_thumb_up_with_tip_not_farther_than_ip_ratio():
    """Regression: real webcam thumbs-up must not fall through to FIST.

    A straight thumb can be almost parallel to the image plane, so the tip's
    wrist-distance is not necessarily 18% larger than the IP joint's.
    """
    p=pose()
    p[1]=[.39,.61,0]; p[2]=[.36,.55,0]; p[3]=[.33,.42,0]; p[4]=[.30,.25,0]
    # Make the four fingers clearly folded like the real camera frame.
    p[8]=[.56,.58,0]; p[12]=[.57,.60,0]; p[16]=[.57,.62,0]; p[20]=[.56,.64,0]
    assert BaselineRecognizer()._static(p)[0] == 'THUMBS_UP'


def test_real_camera_slightly_bent_thumb_up_is_not_fist():
    p=pose()
    # Webcam-like thumbs-up: clearly separated and pointing up, but the IP
    # joint is naturally bent rather than forming a near-perfect 145° line.
    p[1]=[.43,.62,0]; p[2]=[.40,.56,0]; p[3]=[.35,.43,0]; p[4]=[.42,.27,0]
    p[8]=[.56,.58,0]; p[12]=[.57,.60,0]; p[16]=[.57,.62,0]; p[20]=[.56,.64,0]
    assert BaselineRecognizer()._static(p)[0] == 'THUMBS_UP'

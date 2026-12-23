from collections import deque
from math import hypot, sqrt, acos, degrees
import time

TIPS = [4, 8, 12, 16, 20]
PIPS = [3, 6, 10, 14, 18]


class BaselineRecognizer:
    """Low-latency heuristic recognizer for the no-training demo mode."""

    def __init__(self, movement_threshold=.075, smoothing=3, cooldown=.3):
        self.track = deque(maxlen=6)
        self.movement_threshold = movement_threshold
        self.cooldown = cooldown
        self.static_hold_required = max(3, smoothing)
        self.static_candidate = "NO_GESTURE"
        self.static_hold = 0
        self.last_emit = 0.0
        self.last_emitted_gesture = None

    @staticmethod
    def _distance(a, b):
        return sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))

    @staticmethod
    def _angle(a, b, c):
        # Angle ABC. Using joint angles makes finger-state recognition invariant
        # to hand rotation in the camera image.
        ba = [a[i] - b[i] for i in range(3)]
        bc = [c[i] - b[i] for i in range(3)]
        nba = sqrt(sum(v * v for v in ba))
        nbc = sqrt(sum(v * v for v in bc))
        if nba < 1e-6 or nbc < 1e-6:
            return 0.0
        cosine = max(-1.0, min(1.0, sum(ba[i] * bc[i] for i in range(3)) / (nba * nbc)))
        return degrees(acos(cosine))

    def _static(self, lm):
        if len(lm) != 21:
            return "NO_GESTURE", 0.0

        # Index/middle/ring/pinky are extended when the PIP joint is almost
        # straight and the fingertip is farther from the wrist than the PIP.
        # This works with vertical, horizontal and tilted hands.
        finger_joints = [(5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20)]
        extended = []
        for mcp, pip, tip in finger_joints:
            straight = self._angle(lm[mcp], lm[pip], lm[tip]) > 132
            outward = self._distance(lm[tip], lm[0]) > self._distance(lm[pip], lm[0]) * 1.08
            extended.append(straight and outward)
        count = sum(extended)

        palm_scale = max(self._distance(lm[5], lm[17]), .04)
        thumb_index_distance = self._distance(lm[4], lm[8])
        # A thumb is considered extended from its own joint geometry, not from
        # an exaggerated tip-to-palm distance. The old ratio made a natural
        # thumbs-up look like FIST on real camera landmarks.
        thumb_straight = self._angle(lm[2], lm[3], lm[4]) > 125
        # Real thumbs are often slightly bent at the IP joint.  Separation
        # from the palm is a better cue than demanding a nearly straight ray.
        palm_center = [sum(lm[i][axis] for i in (0, 5, 9, 13, 17)) / 5 for axis in range(3)]
        thumb_tip_from_palm = self._distance(lm[4], palm_center)
        thumb_outward = thumb_tip_from_palm > palm_scale * .88
        # Do not compare phalanx lengths: on a real thumb the distal phalanx
        # is commonly shorter than the proximal one.  That old requirement
        # rejected genuine thumbs-up/down and then FIST won as a fallback.
        thumb_ray = self._distance(lm[2], lm[4])
        thumb_reach_required = palm_scale * .62 if palm_scale > .05 else .15
        thumb_base_open = self._distance(lm[2], lm[0]) > palm_scale * .30
        thumb_open = thumb_straight and thumb_outward and thumb_ray > thumb_reach_required and thumb_base_open

        # OK uses a scale-relative threshold instead of fixed image pixels.
        if thumb_index_distance < palm_scale * .42 and sum(extended[1:]) >= 2:
            return "OK", .92
        # Four straight fingers are enough for an open-palm STOP. Requiring a
        # horizontal thumb span made STOP fail whenever the hand was rotated.
        if count >= 4:
            return "STOP", .93

        # Thumb gestures are intentionally evaluated before FIST.
        other_folded = count == 0
        thumb_dy = lm[4][1] - lm[2][1]
        if other_folded and thumb_open and thumb_dy < -palm_scale * .55:
            return "THUMBS_UP", .88
        if other_folded and thumb_open and thumb_dy > palm_scale * .55:
            return "THUMBS_DOWN", .88
        if extended[0] and extended[1] and not extended[2] and not extended[3]:
            return "VICTORY", .90
        if extended[0] and count == 1:
            return "POINT", .90
        if count == 0:
            # Never let FIST swallow a clearly extended thumb. Direction can
            # be ambiguous while the hand rotates, but it is still not a fist.
            if thumb_open:
                return "NO_GESTURE", .45
            # FIST must be compact. Previously every pose with no confidently
            # extended finger fell through to FIST, so partially visible or
            # ambiguous hands were labelled as a fist far too often.
            folded_tip_distances = [self._distance(lm[i], lm[0]) for i in (8, 12, 16, 20)]
            compact_ratio = sum(folded_tip_distances) / (4 * palm_scale)
            if compact_ratio < 3.2:
                return "FIST", .90
            return "NO_GESTURE", .30
        return "NO_GESTURE", .35

    def _can_emit(self, gesture, now):
        if gesture == self.last_emitted_gesture:
            return False
        if now - self.last_emit < self.cooldown:
            return False
        self.last_emit = now
        self.last_emitted_gesture = gesture
        return True

    def predict(self, lm):
        now = time.monotonic()
        cx = sum(point[0] for point in lm) / len(lm)
        cy = sum(point[1] for point in lm) / len(lm)
        self.track.append((cx, cy))

        static_gesture, confidence = self._static(lm)
        gesture = static_gesture
        stable = False
        emit = False

        dx = dy = 0.0
        if len(self.track) >= 2:
            dx = self.track[-1][0] - self.track[0][0]
            dy = self.track[-1][1] - self.track[0][1]
        distance = max(abs(dx), abs(dy))
        recent_dx = recent_dy = 0.0
        if len(self.track) >= 2:
            recent_dx = self.track[-1][0] - self.track[-2][0]
            recent_dy = self.track[-1][1] - self.track[-2][1]
        recent_speed = hypot(recent_dx, recent_dy)
        dominant = max(abs(dx), abs(dy)) / max(min(abs(dx), abs(dy)), .012)

        # A directional command is an intentional swipe, not merely an open
        # palm that drifted while being held for STOP. Require total travel, a
        # sufficiently quick recent step and one clearly dominant axis.
        axis = 0 if abs(dx) > abs(dy) else 1
        coords = [point[axis] for point in self.track]
        steps = [coords[i] - coords[i - 1] for i in range(1, len(coords))]
        wanted_sign = 1 if (dx if axis == 0 else dy) > 0 else -1
        progressing = [step for step in steps if abs(step) >= .004]
        monotonic_ratio = (
            sum(1 for step in progressing if step * wanted_sign > 0) / len(progressing)
            if progressing else 0.0
        )
        deliberate_swipe = (
            static_gesture == "STOP"
            and len(self.track) >= 4
            and distance > max(self.movement_threshold, .07)
            and recent_speed >= .018
            and dominant >= 1.65
            and monotonic_ratio >= .80
        )
        if deliberate_swipe:
            if abs(dx) > abs(dy):
                gesture = "RIGHT" if dx > 0 else "LEFT"
            else:
                gesture = "DOWN" if dy > 0 else "UP"
            confidence = min(.98, .72 + distance)
            stable = True
            emit = self._can_emit(gesture, now)
            self.track.clear()
            self.static_candidate = "NO_GESTURE"
            self.static_hold = 0
            return {
                "gesture": gesture,
                "confidence": round(confidence, 3),
                "stable": stable,
                "emit": emit,
            }

        # STOP/OK need a short stationary hold. This prevents an open palm used
        # for swiping from accidentally firing STOP before the swipe is detected.
        stationary = distance < .05
        if static_gesture != "NO_GESTURE" and (stationary or static_gesture in {"FIST", "POINT"}):
            if static_gesture == self.static_candidate:
                self.static_hold += 1
            else:
                self.static_candidate = static_gesture
                self.static_hold = 1
            stable = self.static_hold >= self.static_hold_required
            if stable:
                emit = self._can_emit(static_gesture, now)
        else:
            self.static_candidate = "NO_GESTURE"
            self.static_hold = 0
            if static_gesture == "NO_GESTURE":
                self.last_emitted_gesture = None

        return {
            "gesture": gesture,
            "confidence": round(confidence, 3),
            "stable": stable,
            "emit": emit,
        }

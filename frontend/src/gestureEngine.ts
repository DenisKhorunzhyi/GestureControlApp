import { FilesetResolver, HandLandmarker } from '@mediapipe/tasks-vision';

export type Prediction = { gesture: string; confidence: number; stable: boolean; emitted?: boolean; latency_ms: number; handedness?: string };
export type PalmMotion = { x: number; y: number; strength: number };
export type HandMetrics = { closure: number; pinch: number; roll: number; spread: number; palmSize: number };
export type HandSample = { handedness: string; landmarks: number[][]; motion: PalmMotion; palm: { x: number; y: number; z: number }; metrics: HandMetrics; prediction: Prediction };
export type EngineSample = { prediction: Prediction; fps: number; hand: boolean; hands: HandSample[] };

const idle = (handedness = 'Unknown'): Prediction => ({ gesture: 'NO_GESTURE', confidence: 0, stable: false, latency_ms: 0, handedness });
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const dist = (a: any, b: any) => Math.hypot(a.x - b.x, a.y - b.y, (a.z || 0) - (b.z || 0));
// MediaPipe handedness assumes a mirrored/selfie image. We analyse the raw
// camera frame and mirror only with CSS, so swap labels to keep the user's
// physical right hand bound to the RIGHT object.
const physicalHandedness = (name: string) => name === 'Left' ? 'Right' : name === 'Right' ? 'Left' : name;

function metrics(lm: any[]): HandMetrics {
  const palm = Math.max(dist(lm[5], lm[17]), 0.035);
  const folded = [8, 12, 16, 20].map(i => clamp(1 - dist(lm[i], lm[0]) / (palm * 2.7), 0, 1));
  const closure = folded.reduce((a, b) => a + b, 0) / folded.length;
  const pinch = clamp(1 - dist(lm[4], lm[8]) / (palm * 1.25), 0, 1);
  const roll = Math.atan2(lm[17].y - lm[5].y, lm[17].x - lm[5].x);
  const spread = clamp(dist(lm[4], lm[20]) / palm, .35, 3.2);
  const palmSize = (dist(lm[0], lm[9]) + dist(lm[5], lm[17])) / 2;
  return { closure, pinch, roll, spread, palmSize };
}

export async function startGestureEngine(video: HTMLVideoElement, canvas: HTMLCanvasElement, onSample: (s: EngineSample) => void, onCommand: (p: Prediction) => void) {
  const stream = await navigator.mediaDevices.getUserMedia({ video: { width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 60 } } });
  video.srcObject = stream;
  await video.play();
  const session = await fetch('/api/sessions', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ mode: 'baseline', camera_label: stream.getVideoTracks()[0]?.label }) }).then(r => r.json());
  const ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws/recognition/${session.id}`);
  const vision = await FilesetResolver.forVisionTasks('https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.22-rc.20250304/wasm');
  const detector = await HandLandmarker.createFromOptions(vision, { baseOptions: { modelAssetPath: 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task' }, runningMode: 'VIDEO', numHands: 2, minHandDetectionConfidence: .5, minHandPresenceConfidence: .5, minTrackingConfidence: .5 });
  let raf = 0, closed = false, frames = 0, fps = 0, fpsAt = performance.now();
  const predictions: Record<string, Prediction> = {}, prev: Record<string, { x: number; y: number }> = {}, smooth: Record<string, { x: number; y: number }> = {};
  ws.onmessage = e => { const p = JSON.parse(e.data) as Prediction; const h = p.handedness || 'Unknown'; predictions[h] = p; if (p.emitted) onCommand(p); };
  const links = [[0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],[5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],[13,17],[17,18],[18,19],[19,20],[0,17]];
  function draw(result: any) {
    const ctx = canvas.getContext('2d'); canvas.width = video.videoWidth; canvas.height = video.videoHeight; if (!ctx) return; ctx.clearRect(0, 0, canvas.width, canvas.height);
    result.landmarks.forEach((lm: any[], i: number) => { const h = physicalHandedness(result.handedness?.[i]?.[0]?.categoryName || '?'); ctx.strokeStyle = i ? '#ffb86b' : '#62e6ce'; ctx.fillStyle = ctx.strokeStyle; ctx.lineWidth = 2.2; links.forEach(([a,b]) => { ctx.beginPath(); ctx.moveTo(lm[a].x * canvas.width, lm[a].y * canvas.height); ctx.lineTo(lm[b].x * canvas.width, lm[b].y * canvas.height); ctx.stroke(); }); lm.forEach(p => { ctx.beginPath(); ctx.arc(p.x * canvas.width, p.y * canvas.height, 3.2, 0, Math.PI * 2); ctx.fill(); }); ctx.font = 'bold 16px monospace'; ctx.fillText(h === 'Left' ? 'L' : 'R', lm[0].x * canvas.width + 10, lm[0].y * canvas.height); });
  }
  function loop() {
    if (closed) return;
    const now = performance.now(), result = detector.detectForVideo(video, now); frames++;
    if (now - fpsAt > 1000) { fps = Math.round(frames * 1000 / (now - fpsAt)); frames = 0; fpsAt = now; }
    draw(result);
    const hands: HandSample[] = result.landmarks.map((lm: any[], i: number) => {
      const handedness = physicalHandedness(result.handedness?.[i]?.[0]?.categoryName || `Hand${i + 1}`);
      const ids = [0,5,9,13,17], cx = ids.reduce((a,j) => a + lm[j].x, 0) / ids.length, cy = ids.reduce((a,j) => a + lm[j].y, 0) / ids.length, cz = ids.reduce((a,j) => a + lm[j].z, 0) / ids.length;
      let motion = { x: 0, y: 0, strength: 0 };
      if (prev[handedness]) { const rx = -(cx - prev[handedness].x) * 18, ry = -(cy - prev[handedness].y) * 18, sm = smooth[handedness] || { x: 0, y: 0 }; sm.x = sm.x * .45 + rx * .55; sm.y = sm.y * .45 + ry * .55; smooth[handedness] = sm; const x = Math.abs(sm.x) < .012 ? 0 : clamp(sm.x, -1, 1), y = Math.abs(sm.y) < .012 ? 0 : clamp(sm.y, -1, 1); motion = { x, y, strength: clamp(Math.hypot(x, y), 0, 1) }; }
      prev[handedness] = { x: cx, y: cy };
      if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ type: 'landmarks', timestamp: Date.now() / 1000, handedness, landmarks: lm.map(p => [p.x,p.y,p.z]) }));
      return { handedness, landmarks: lm.map(p => [p.x,p.y,p.z]), motion, palm: { x: cx, y: cy, z: cz }, metrics: metrics(lm), prediction: predictions[handedness] || idle(handedness) };
    });
    onSample({ prediction: hands[0]?.prediction || idle(), fps, hand: hands.length > 0, hands }); raf = requestAnimationFrame(loop);
  }
  loop();
  return () => { closed = true; cancelAnimationFrame(raf); ws.close(); detector.close(); stream.getTracks().forEach(t => t.stop()); fetch(`/api/sessions/${session.id}/finish`, { method: 'POST' }).catch(() => {}); };
}

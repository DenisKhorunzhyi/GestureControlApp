# GestureControl Laboratory — Expanded Design

## Goal
Turn the existing GestureControl prototype into a substantial master's-project laboratory for real-time hand-gesture recognition, experimentation, model management and interactive demonstration.

## Product areas
1. Live Laboratory: webcam, landmarks, recognition telemetry, calibration, command history and pipeline state.
2. 3D Gesture Playground: a WebGL scene controlled by recognized LEFT/RIGHT/UP/DOWN, STOP and OK commands; keyboard controls remain as an accessibility/demo fallback.
3. Experiments: guided benchmark protocol with target gestures, attempts, correctness, false triggers, latency and confusion-style result matrix.
4. Sessions & Analytics: persistent session/event history, aggregate statistics and CSV export.
5. Model Registry: model metadata, active version, labels, sequence length and evaluation metrics.
6. Training & Datasets: dataset readiness, preparation/training stages, configurable sequence/model parameters and documented CLI workflow.
7. Settings & Diagnostics: thresholds, temporal filtering, cooldown, movement threshold, privacy and backend health.

## Architecture
The browser owns raw video and MediaPipe hand landmark extraction. Only 21x3 normalized landmarks are sent over WebSocket. FastAPI runs heuristic or ONNX recognition, temporal filtering and persistence. PostgreSQL is the production store; SQLite remains a developer/test fallback. React renders the laboratory UI and Three.js renders the 3D playground.

## 3D command semantics
- LEFT/RIGHT: translate object on X.
- UP/DOWN: translate object on Y.
- OK: toggle interaction mode between MOVE and ROTATE.
- STOP: freeze/unfreeze the scene.
Commands are applied only for stable emitted predictions. The scene displays a command HUD and a short action trail.

## Visual system
Engineering/laboratory aesthetic: dark neutral canvas, warm off-white typography, restrained cyan/green status accents, hairline borders, dense but legible monospace telemetry. No decorative gradients, glassmorphism, oversized AI marketing cards or chatbot visual language.

## Verification
Backend unit/API tests cover recognition, analytics and experiment scoring. Frontend TypeScript build verifies page/component integration. Python compileall verifies all Python modules. Docker Compose config is validated when Docker is available.

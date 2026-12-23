# Advanced Interaction Design

## Goal
Upgrade GestureControl drawing and 3D interaction while preserving the simple five-tab UI.

## Drawing
Drawing uses a latched pen state rather than requiring POINT to remain classified continuously. A stable POINT selects/arms a hand and toggles the pen down; FIST lifts/pauses it; VICTORY selects eraser. While pen is down, the index fingertip remains the continuous pointer even when the classifier temporarily changes. Input passes through adaptive smoothing and a dead-zone to reduce jitter. The page supports Pen, Marker, Eraser, Line, Rectangle, Circle, Arrow, Undo, Redo, Clear, brush size, and color. Shape modes use a start point and live preview, then commit on FIST/pen-up.

## 3D control
Left and right hands independently control two objects. FIST grabs the corresponding object; continuous palm position moves it. A fist closure metric continuously squashes the held mesh. When both hands grab the same interaction target (Two-hand mode), hand separation controls scale and the line between palms controls rotation. Independent mode remains the default so two objects can move simultaneously. Additional actions: POINT selects, OK cycles geometry, VICTORY resets, THUMBS_UP/DOWN scales selected object.

## Recognition
Static recognition uses rotation-tolerant joint angles, palm-relative distances, and confidence margins. Per-hand temporal state remains independent. Continuous interaction never waits on backend gesture confirmation; MediaPipe landmarks drive pointer/object coordinates locally, while stable gestures change modes/actions.

## UX
Top navigation remains Live, 3D Control, Drawing, Benchmark, Settings. Drawing and 3D show concise gesture hints and visible current mode/state without dashboard clutter.

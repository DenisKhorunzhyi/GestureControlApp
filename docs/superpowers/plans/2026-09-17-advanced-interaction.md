# Advanced Interaction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add latched air-writing, shape drawing, richer two-hand 3D manipulation, deformation, and stronger recognition.

**Architecture:** MediaPipe landmarks provide the low-latency continuous channel in the browser. Stable backend gestures only switch tools/actions. 3D uses independent spring targets plus closure deformation and optional two-hand transforms.

**Tech Stack:** React, TypeScript, MediaPipe Tasks Vision, Three.js, FastAPI/Python baseline recognizer.

**Spec:** `docs/superpowers/specs/2026-09-17-advanced-interaction-design.md`

## Global Constraints
- Keep five top-level tabs.
- Two objects remain independently movable.
- Drawing must continue without requiring POINT to remain held.
- Raw video stays in the browser.

### Task 1: Recognition regression coverage
- [ ] Add failing rotated/partially bent finger tests.
- [ ] Run tests and observe failure.
- [ ] Improve finger-state confidence/geometry.
- [ ] Run tests green.

### Task 2: Continuous hand metrics
- [ ] Add pure hand closure/pinch/orientation metrics to frontend engine.
- [ ] Expose metrics on HandSample without changing websocket protocol.

### Task 3: Drawing interaction
- [ ] Implement latched pen/eraser state and smoothed pointer.
- [ ] Add Pen/Marker/Eraser/Line/Rectangle/Circle/Arrow.
- [ ] Add Undo/Redo and live shape preview.

### Task 4: 3D manipulation
- [ ] Add grab deformation based on closure.
- [ ] Add independent two-object movement and selection/actions.
- [ ] Add two-hand stretch/rotate mode.
- [ ] Improve lighting/materials and camera framing.

### Task 5: Verification/package
- [ ] Run backend tests and Python compile.
- [ ] Run frontend TypeScript/build when dependencies are available.
- [ ] Validate compose config and ZIP integrity.

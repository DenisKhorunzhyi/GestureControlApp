# Realtime UX Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a website-style GestureControl demo with clear gesture guidance and low-latency smooth 3D control.

**Architecture:** Keep MediaPipe landmark extraction in the browser and FastAPI recognition on the backend. Add a client-side continuous palm-motion signal for the interactive 3D scene while keeping stable semantic gesture events on the backend.

**Tech Stack:** React, TypeScript, MediaPipe Tasks Vision, Three.js, FastAPI, pytest.

**Spec:** `docs/superpowers/specs/2026-09-17-realtime-ux-design.md`

## Global Constraints
- Raw video stays in the browser.
- Six commands remain STOP, OK, LEFT, RIGHT, UP, DOWN.
- Baseline mode must work without a trained classifier.
- Existing API and session persistence remain compatible.

---

### Task 1: Responsive baseline recognition
**Files:** Modify `backend/app/recognition/baseline.py`, `backend/app/main.py`; Test `backend/tests/test_baseline.py`.
- [ ] Add a failing test proving a deliberate swipe is detected within five samples.
- [ ] Run the test and confirm failure.
- [ ] Shorten motion history and cooldown while preserving static gesture behavior.
- [ ] Run backend tests.

### Task 2: Continuous browser motion signal
**Files:** Modify `frontend/src/gestureEngine.ts`.
- [ ] Extend engine samples with smoothed palm motion.
- [ ] Compute motion from palm center every MediaPipe frame with dead-zone and clamping.
- [ ] Keep WebSocket semantic predictions unchanged.

### Task 3: Website shell and Live demo
**Files:** Modify `frontend/src/App.tsx`, `frontend/src/pages/Live.tsx`, `frontend/src/styles.css`.
- [ ] Replace left rail with horizontal site header.
- [ ] Make camera and six gesture guide the Live page focus.
- [ ] Keep only essential recognition status and metrics.

### Task 4: Smooth 3D Playground
**Files:** Modify `frontend/src/pages/Playground.tsx`, `frontend/src/styles.css`.
- [ ] Feed continuous palm motion into target position/rotation.
- [ ] Lerp Three.js object to target each animation frame.
- [ ] Keep STOP/OK discrete and keyboard fallback.
- [ ] Simplify Playground UI.

### Task 5: Verification and packaging
**Files:** Update `DEMO.md`.
- [ ] Run pytest and Python compileall.
- [ ] Run TypeScript/Vite build if dependencies can be installed.
- [ ] Package the verified project as a new ZIP.

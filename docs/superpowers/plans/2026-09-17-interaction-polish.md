# Interaction Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make STOP reliable, drawing visibly controllable, 3D objects throwable/spinnable, themes selectable, and benchmark decisions explainable.

**Architecture:** Static pose recognition remains backend-side while deliberate swipe intent uses trajectory velocity/dominance gates. Drawing and 3D consume local MediaPipe hand samples for low latency. Theme state is browser-local UI state applied on the document root.

**Tech Stack:** Python/FastAPI baseline recognizer; React/TypeScript/Vite; MediaPipe Tasks Vision; Three.js; CSS.

**Spec:** `docs/superpowers/specs/2026-09-17-interaction-polish-design.md`

## Global Constraints
- Keep top navigation Live · 3D Control · Drawing · Benchmark · Settings.
- Raw camera frames stay browser-side.
- Port remains 90.

---

### Task 1: STOP vs swipe intent
**Files:** Modify `backend/app/recognition/baseline.py`; Test `backend/tests/test_baseline.py`
- [ ] Add failing jitter/slow-open-palm regression tests.
- [ ] Implement displacement + velocity + axis-dominance gates.
- [ ] Run backend tests.

### Task 2: Drawing cursor and handwriting feedback
**Files:** Modify `frontend/src/pages/Drawing.tsx`, `frontend/src/styles.css`
- [ ] Add canvas-space cursor overlay driven by fingertip.
- [ ] Distinguish hover/draw/erase states and improve adaptive smoothing.
- [ ] Verify TypeScript build.

### Task 3: 3D throw/spin interaction
**Files:** Modify `frontend/src/pages/Playground.tsx`
- [ ] Track hand velocity while grabbed and convert fast release to angular impulse.
- [ ] Preserve two independent objects and two-hand stretch.
- [ ] Verify TypeScript build.

### Task 4: Themes, benchmark explanation, diploma title
**Files:** Modify `frontend/src/App.tsx`, `frontend/src/pages/Settings.tsx`, `frontend/src/pages/Experiments.tsx`, `frontend/src/styles.css`, `README.md`
- [ ] Add theme selector and CSS variables.
- [ ] Show candidate/stable/confidence in benchmark.
- [ ] Update Ukrainian diploma title.
- [ ] Run full verification and package ZIP.

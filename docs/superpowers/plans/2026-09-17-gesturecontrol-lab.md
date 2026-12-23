# GestureControl Laboratory Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expand GestureControl into a master's-level real-time gesture-recognition laboratory with an interactive 3D demonstration.

**Architecture:** MediaPipe stays client-side; normalized landmarks flow to FastAPI over WebSocket. Recognition events are persisted and exposed through analytics/experiment APIs. React provides laboratory workspaces; Three.js provides the interactive gesture-controlled scene.

**Tech Stack:** React, TypeScript, Vite, Three.js, MediaPipe Tasks Vision, Recharts, FastAPI, SQLAlchemy, PostgreSQL, NumPy, ONNX Runtime, PyTorch training profile, Docker Compose.

**Spec:** `docs/superpowers/specs/2026-09-17-gesturecontrol-lab-design.md`

## Global Constraints
- Raw video is not sent to the backend or persisted.
- Baseline must work without a pretrained gesture classifier.
- Six commands: STOP, OK, LEFT, RIGHT, UP, DOWN.
- Default Docker profile must remain CPU-only.

---

### Task 1: Recognition and analytics backend
- [ ] Add failing tests for analytics and gesture helpers.
- [ ] Split reusable schemas/services from API entrypoint.
- [ ] Add analytics, diagnostics and CSV endpoints.
- [ ] Run backend tests.

### Task 2: Experiment subsystem
- [ ] Add experiment scoring tests.
- [ ] Add experiment DB records and REST endpoints.
- [ ] Persist attempts and summary metrics.
- [ ] Run backend tests.

### Task 3: Laboratory frontend shell
- [ ] Add typed API client and reusable visual components.
- [ ] Replace prototype navigation/styles with laboratory design system.
- [ ] Expand Live workspace telemetry and controls.
- [ ] Build TypeScript frontend.

### Task 4: 3D Gesture Playground
- [ ] Add Three.js dependency and scene component.
- [ ] Connect stable recognition commands to scene controller.
- [ ] Add keyboard fallback, command HUD and reset/freeze controls.
- [ ] Build TypeScript frontend.

### Task 5: Research workspaces
- [ ] Implement Experiments, Analytics, Datasets, Model and Training pages.
- [ ] Add charts, session detail, CSV export and model metadata.
- [ ] Build TypeScript frontend.

### Task 6: Documentation and release verification
- [ ] Update README/API/architecture/training/testing docs.
- [ ] Run pytest and compileall.
- [ ] Run npm build when dependencies are available.
- [ ] Validate archive contents and create release ZIP.

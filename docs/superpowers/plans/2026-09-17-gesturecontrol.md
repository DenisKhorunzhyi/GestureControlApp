# GestureControl Implementation Plan
> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build the complete local Docker Compose gesture-recognition demonstration and an extensible ML training path.
**Architecture:** MediaPipe runs in React and transmits landmarks over WebSocket to FastAPI. Baseline geometry/motion rules provide immediate recognition; PostgreSQL persists sessions/events; a GRU exports to ONNX.
**Tech Stack:** React, TypeScript, Vite, MediaPipe, FastAPI, SQLAlchemy, PostgreSQL, NumPy, ONNX Runtime, PyTorch, Docker, Nginx.
**Spec:** `docs/superpowers/specs/2026-09-17-gesturecontrol-design.md`

## Tasks
- [x] Compose/Nginx/database foundation with health endpoint.
- [x] Baseline static and motion recognizer plus temporal stability/cooldown.
- [x] Realtime WebSocket and event persistence.
- [x] React laboratory UI with live camera, landmarks, metrics and history pages.
- [x] Model/settings/training surfaces and API contracts.
- [x] GRU sequence classifier, sequence builder and ONNX export scripts.
- [x] Documentation and baseline unit tests.
- [ ] Full Docker/browser smoke test on a Docker-capable host.

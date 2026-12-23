# GestureControl realtime UX redesign

## Goal
Replace the dashboard-like left sidebar with a website-style top navigation, simplify Live and Playground around the demonstration task, expose six gesture examples near the camera, and make 3D motion react continuously to palm movement without waiting for a stable backend command.

## Interaction model
- Live: camera is primary; hand skeleton, current recognition, six gesture hints, FPS and latency remain visible. Research/debug panels move off the main demonstration surface.
- Playground: Three.js scene is primary; camera and gesture hints are compact. LEFT/RIGHT/UP/DOWN palm motion controls a target continuously and Three.js interpolates toward it every animation frame. STOP and OK remain discrete commands.
- Backend: dynamic swipe detection uses a shorter trajectory and lower cooldown while retaining temporal stability and event persistence.
- Navigation: horizontal site header with brand and routes, no numbered AI-dashboard rail.

## Safety and fallback
Camera errors remain visible. Keyboard arrows, Enter and Space continue to work for defense/demo fallback, but are presented as a compact hint rather than a full panel.

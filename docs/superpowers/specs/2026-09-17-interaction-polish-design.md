# GestureControl interaction polish design

Approved scope: improve STOP vs directional recognition; add visible drawing cursor/pen state and handwriting-oriented smoothing; add 3D throw/spin inertia while preserving independent two-object manipulation and two-hand stretch; add selectable UI color themes; update diploma title to «Дослідження та розроблення системи розпізнавання жестів людини в реальному часі»; make Benchmark expose candidate/stable confidence.

Recognition separates static pose from dynamic intent. STOP wins for open-palm jitter/slow movement; arrows require a deliberate displacement, sufficient recent velocity, and a dominant axis. Continuous drawing/3D coordinates remain local MediaPipe data, independent of command stability.

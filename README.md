# GestureControl

**Тема магістерської роботи:** «Дослідження та розроблення системи розпізнавання жестів людини в реальному часі» Laboratory

Магістерський проєкт **«Розроблення системи розпізнавання жестів людини в реальному часі»**.

GestureControl Laboratory — локальна вебсистема для дослідження розпізнавання жестів, realtime-демонстрації, збору експериментальних метрик та підготовки власної temporal ML-моделі.

## Що є в системі

- **Live Laboratory** — webcam, MediaPipe Hand Landmarker, skeleton overlay, confidence, FPS, backend latency, temporal stability та event timeline.
- **3D Gesture Playground** — WebGL/Three.js сцена: LEFT/RIGHT/UP/DOWN рухають або обертають об'єкт, OK перемикає MOVE/ROTATE, STOP заморожує/відновлює сцену. Є keyboard fallback для захисту демонстрації.
- **Experiments** — контрольований протокол із 6 жестів, attempts, correct/incorrect та accuracy.
- **Analytics** — агреговані sessions/events, confidence, latency та class distribution.
- **Sessions** — архів сеансів, деталізація events та CSV export.
- **Datasets** — Jester/HaGRID mapping і пояснення landmark cache pipeline.
- **Models** — baseline + registry для ONNX-моделей.
- **Training** — GRU pipeline, параметри sequence/hidden/epochs та окремий Docker profile.
- **Settings / Diagnostics** — thresholds, smoothing, cooldown, movement threshold, privacy та runtime diagnostics.

## Архітектурна приватність

Raw video **не передається** на backend. MediaPipe працює у браузері, а FastAPI отримує тільки нормалізовані `21 × 3` landmarks. У PostgreSQL зберігаються тільки метадані сеансу та розпізнані events.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

Відкрити `http://localhost:8080`.

## Навчання

Після підготовки `/app/datasets/prepared/sequences.npz`:

```bash
docker compose --profile training run --rm training
```

Training image містить PyTorch/MediaPipe/OpenCV і не збільшує production backend image.

## Команди baseline

| Команда | Принцип |
|---|---|
| STOP | відкрита долоня, геометрія пальців |
| OK | контакт thumb/index + стан інших пальців |
| LEFT / RIGHT | горизонтальна траєкторія центра долоні |
| UP / DOWN | вертикальна траєкторія центра долоні |

Temporal smoothing, confidence threshold та cooldown зменшують false triggers.

## Перевірка

```bash
PYTHONPATH=backend pytest -q backend/tests
python -m compileall backend
npm --prefix frontend install
npm --prefix frontend run build
```

Детальніше: `ARCHITECTURE.md`, `API.md`, `DATASETS.md`, `TRAINING.md`, `TESTING.md`.

## Advanced interaction modes

- **Drawing:** show POINT once to put the virtual pen down; FIST lifts it. Pen, marker, eraser, line, rectangle, circle and arrow tools are available with Undo/Redo.
- **3D Control:** two hands can independently move two objects. Fist closure deforms an object; Two-hand stretch mode scales and rotates the selected object from hand separation.
- **Recognition:** rotation-tolerant finger geometry and per-hand temporal recognition are combined with direct local MediaPipe coordinates for low-latency interaction.

## Оновлене жестове керування

- Малювання: лінія створюється лише поки рука має позу POINT; кулак або інша поза піднімає перо. Ліва і права руки мають незалежні курсори. Швидкі рухи інтерполюються, тому штрих не розсипається на точки.
- 3D: можна вибрати сферу, куб, ікосаедр або тор. Кулак захоплює об'єкт, розмах великий палець–мізинець керує масштабом, а наближення/віддалення руки від камери керує глибиною. Дві руки можуть керувати двома об'єктами або розтягувати один.
- Напрямки: LEFT/RIGHT/UP/DOWN вимагають монотонного швидкого свайпу з домінуючою віссю; дрейф, тремтіння та діагональні рухи відсікаються.

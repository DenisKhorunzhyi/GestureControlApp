import { useEffect, useRef, useState } from 'react';
import { startGestureEngine, type HandSample, type Prediction } from '../gestureEngine';

const GESTURES = [
  ['STOP', '✋', 'Відкрита долоня'],
  ['OK', '👌', 'Великий + вказівний'],
  ['FIST', '✊', 'Стиснутий кулак'],
  ['POINT', '☝', 'Вказівний палець'],
  ['VICTORY', '✌', 'Два пальці'],
  ['THUMBS_UP', '👍', 'Великий палець вгору'],
  ['THUMBS_DOWN', '👎', 'Великий палець вниз'],
  ['LEFT', '←', 'Швидкий рух ліворуч'],
  ['RIGHT', '→', 'Швидкий рух праворуч'],
  ['UP', '↑', 'Швидкий рух вгору'],
  ['DOWN', '↓', 'Швидкий рух вниз'],
] as const;

const DIRECTIONS = new Set(['LEFT', 'RIGHT', 'UP', 'DOWN']);

function visualGesture(gesture: string, mirror: boolean) {
  if (!mirror) return gesture;
  if (gesture === 'LEFT') return 'RIGHT';
  if (gesture === 'RIGHT') return 'LEFT';
  return gesture;
}

export default function Live() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const stopEngine = useRef<(() => void) | null>(null);
  const directionTimer = useRef<number | null>(null);

  const [running, setRunning] = useState(false);
  const [hands, setHands] = useState<HandSample[]>([]);
  const [fps, setFps] = useState(0);
  const [mirror, setMirror] = useState(true);
  const [recentDirection, setRecentDirection] = useState<string | null>(null);

  function showDirectionalCommand(prediction: Prediction) {
    if (!DIRECTIONS.has(prediction.gesture)) return;
    const gesture = visualGesture(prediction.gesture, mirror);
    setRecentDirection(gesture);
    if (directionTimer.current !== null) window.clearTimeout(directionTimer.current);
    directionTimer.current = window.setTimeout(() => setRecentDirection(null), 750);
  }

  async function startCamera() {
    if (!videoRef.current || !canvasRef.current) return;
    stopEngine.current = await startGestureEngine(
      videoRef.current,
      canvasRef.current,
      (sample) => {
        setHands(sample.hands);
        setFps(sample.fps);
      },
      showDirectionalCommand,
    );
    setRunning(true);
  }

  function stopCamera() {
    stopEngine.current?.();
    stopEngine.current = null;
    setRunning(false);
    setHands([]);
    setFps(0);
    setRecentDirection(null);
  }

  useEffect(() => () => {
    stopEngine.current?.();
    if (directionTimer.current !== null) window.clearTimeout(directionTimer.current);
  }, []);

  const activeGestures = new Set(
    hands
      .filter((hand) => hand.prediction.stable && hand.prediction.confidence >= 0.7)
      .map((hand) => visualGesture(hand.prediction.gesture, mirror)),
  );
  if (recentDirection) activeGestures.add(recentDirection);

  return (
    <div className="demoPage">
      <section className="demoIntro">
        <div>
          <span className="pageLabel">РОЗПІЗНАВАННЯ НАЖИВО · ДВІ РУКИ</span>
          <h1>Покажіть жест</h1>
          <p>Система відстежує обидві руки незалежно. Стрілка свайпу залишається підсвіченою короткий час, щоб результат було добре видно.</p>
        </div>
        <div className="headActions">
          <button className="ghost" onClick={() => setMirror((value) => !value)}>Дзеркало: {mirror ? 'увімкнено' : 'вимкнено'}</button>
          <button className={running ? 'danger' : 'primary'} onClick={running ? stopCamera : startCamera}>{running ? 'Зупинити камеру' : 'Увімкнути камеру'}</button>
        </div>
      </section>

      <section className="liveDemoGrid">
        <div className="cameraStage">
          <video ref={videoRef} muted playsInline className={mirror ? 'mirror' : ''} />
          <canvas ref={canvasRef} className={mirror ? 'mirror' : ''} />
          {!running && <div className="cameraEmpty"><b>Камера вимкнена</b><span>Увімкніть камеру та покажіть одну або дві руки.</span></div>}
          <div className="handResults">
            {hands.map((hand) => (
              <div key={hand.handedness}>
                <small>{hand.handedness === 'Left' ? 'ЛІВА РУКА' : 'ПРАВА РУКА'}</small>
                <b>{hand.prediction.stable ? visualGesture(hand.prediction.gesture, mirror).replaceAll('_', ' ') : 'ВІДСТЕЖЕННЯ'}</b>
                <span>{hand.prediction.stable ? `${Math.round(hand.prediction.confidence * 100)}%` : '—'}</span>
              </div>
            ))}
          </div>
        </div>

        <aside className="gestureGuide">
          <div className="guideTitle"><span>БІБЛІОТЕКА ЖЕСТІВ</span><h2>Доступні жести</h2><p>Для напрямку зробіть виразний рух відкритою долонею приблизно на 10–15 см.</p></div>
          <div className="gestureCards compactGestureCards">
            {GESTURES.map(([id, icon, hint]) => <div className={`gestureCard ${activeGestures.has(id) ? 'active' : ''}`} key={id}><b>{icon}</b><div><strong>{id.replaceAll('_', ' ')}</strong><span>{hint}</span></div></div>)}
          </div>
          <div className="compactStats"><span><b>{fps || '—'}</b> FPS</span><span><b>{hands.length}</b> рук</span></div>
        </aside>
      </section>
    </div>
  );
}

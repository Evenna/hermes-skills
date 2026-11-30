# Lottie & Rive — Web Animation Runtimes

Use when the animation is exported from a design tool (Lottie: After Effects → JSON) or uses an interactive state machine (Rive: proprietary `.riv`). These are *playback runtimes*, not programming libraries — they complement GSAP/Anime.js, not replace them.

## Lottie — After Effects JSON Replay

Install:
```bash
npm install lottie-web
npm install lottie-react  # React version
```

### Basic playback (lottie-web)
```javascript
import lottie from 'lottie-web';
import animationData from './animation.json';

const anim = lottie.loadAnimation({
  container: document.getElementById('lottie-container'),
  renderer: 'svg',  // 'svg' | 'canvas' | 'html'
  loop: true,
  autoplay: true,
  animationData,
});
anim.setSpeed(1.5);
anim.goToAndPlay(30, true);
anim.playSegments([20, 60], true);  // play only a segment
```

**Key API:**
- `play()` / `pause()` / `stop()` / `destroy()`
- `setSpeed(n)` — 1 = normal, 2 = double
- `setDirection(1 | -1)` — forward / reverse
- `goToAndPlay(frame, isFrame)` / `goToAndStop(frame, isFrame)`
- Events: `complete`, `loopComplete`, `enterFrame`, `DOMLoaded`

### React (lottie-react)
```jsx
import Lottie from 'lottie-react';
import animationData from './animation.json';

function LoadingAnimation() {
  const lottieRef = useRef();
  return (
    <Lottie
      lottieRef={lottieRef}
      animationData={animationData}
      loop={true} autoplay={true}
      style={{ width: 200, height: 200 }}
    />
  );
}
```

### Hover interaction
```jsx
function AnimatedIcon({ animationData }) {
  const lottieRef = useRef();
  return (
    <div
      onMouseEnter={() => lottieRef.current.play()}
      onMouseLeave={() => lottieRef.current.stop()}
    >
      <Lottie lottieRef={lottieRef} animationData={animationData} loop={false} autoplay={false} style={{ width: 48, height: 48 }} />
    </div>
  );
}
```

### Use cases
Loading animations, success/error state feedback, brand animations (logo, splash), animated icons replacing static SVG or GIF.

### Resources
- [LottieFiles.com](https://lottiefiles.com) — free animation library (download JSON directly)
- [Bodymovin AE plugin](https://aescripts.com/bodymovin/) — designer export tool

### Pitfalls
1. JSON file size — complex AE exports can exceed 500KB; use [LottieFiles Optimizer](https://lottiefiles.com/tools/optimizer)
2. AE feature parity incomplete — 3D layers and some blend modes unsupported; designer must avoid them
3. SVG renderer limitations — use `renderer: 'canvas'` for complex animations (loses CSS interactivity)
4. Runtime color/text changes require AE Expressions set up by designer — not automatic
5. Library version fragmentation — `lottie-web`, `lottie-react`, `@lottiefiles/react-lottie-player` have different APIs; pick one per project

---

## Rive — Interactive State Machine Animations

Rive lets you drive animation behavior with booleans, triggers, and number inputs at runtime. Unlike Lottie (fixed playback), Rive responds to user input via a state machine.

Install:
```bash
npm install @rive-app/canvas   # Vanilla
npm install @rive-app/react    # React
```

### Basic playback
```javascript
import { Rive } from '@rive-app/canvas';

const r = new Rive({
  src: 'animation.riv',
  canvas: document.getElementById('canvas'),
  autoplay: true,
});
```

### State machine + input control
```javascript
import { Rive } from '@rive-app/canvas';

const r = new Rive({
  src: 'button.riv',
  canvas: document.getElementById('canvas'),
  stateMachines: 'ButtonMachine',
  autoplay: true,
  onLoad: () => {
    const hovered = r.stateMachineInputs('ButtonMachine')
      .find(i => i.name === 'isHovered');
    document.getElementById('canvas').addEventListener('mouseenter', () => hovered.value = true);
    document.getElementById('canvas').addEventListener('mouseleave', () => hovered.value = false);
  }
});
```

### React hook integration
```tsx
import { useRive, useStateMachineInput } from '@rive-app/react-canvas';

function AnimatedIcon() {
  const { rive, RiveComponent } = useRive({
    src: 'icon.riv',
    stateMachines: 'IconMachine',
    autoplay: true,
  });
  const hover = useStateMachineInput(rive, 'IconMachine', 'isHovered');
  return (
    <RiveComponent
      onMouseEnter={() => hover && (hover.value = true)}
      onMouseLeave={() => hover && (hover.value = false)}
    />
  );
}
```

### Use cases: interactive icons, game UI (health bars, cooldowns), onboarding with branching paths, data-driven gauges and progress rings

### Rive pitfalls
- `.riv` is proprietary binary — requires Rive editor for authoring
- Bundle size ~60KB (heavier than Lottie)
- HiDPI blurring: call `r.resizeDrawingSurfaceToCanvas()` on load AND on resize
- Canvas has no built-in accessibility — add `aria-label` and `role="img"` manually
- `useStateMachineInput` returns `null` until the `.riv` file loads — always null-check

---

## When to Choose Which

| Criterion | Lottie | Rive | GSAP/Anime.js |
|---|---|---|---|
| Source | After Effects export | Rive editor (proprietary) | Hand-coded JS |
| Interactivity | Scripted playback only | Full state machine | Full — anything JS can do |
| Bundle size | ~10KB | ~60KB | 27KB (GSAP) / 6KB (Anime.js) |
| Use case | Decorative, splash, loading | Icons, game UI, interactive | Custom UI animation, scroll effects |
| File format | Open JSON | Binary `.riv` | Code |

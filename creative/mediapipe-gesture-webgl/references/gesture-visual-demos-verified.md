# Verified Hand Gesture Visual Effect Browser Demos

Curated 2025-06 — confirmed accessible URLs for hand tracking + visual effects demos.
Use these as reference/inspiration when user asks for "TouchDesigner风格手势特效" or similar.

## Key User Description Pattern
"摄像头拍手经过的地方有一些特效" — hand passes through, visual effects appear where hand was.
This is the classic TouchDesigner particle/trail interaction paradigm.

---

## High-Impact Confirmed Working Demos

### Fluid / Flow Field
| Demo | URL | Tech | Notes |
|------|-----|------|-------|
| **Pavel's WebGL Fluid Simulation** | https://paveldogreat.github.io/WebGL-Fluid-Simulation/ | WebGL | Base engine used in Evenna/WebGL-Fluid-Simulation |
| **WebGL Hand Flow Field** | https://codepen.io/crnacura/pen/YzjXrqN | WebGL + MediaPipe | Flow field particles, TouchDesigner-closest feel |

### Particles from Fingertips
| Demo | URL | Tech | Notes |
|------|-----|------|-------|
| **Hand Tracking Particle Effect** | https://codepen.io/miguelsolorio/pen/ZEbOpJN | MediaPipe | Particles from all 21 landmarks |
| **Hand Tracking Particles** | https://codepen.io/uuuuuulala/pen/bGpVmPX | MediaPipe | Colorful particle trail |
| **Hand Particles (Jhey)** | https://codepen.io/jh3y/pen/QWrNpEv | MediaPipe | Clean fingertip emission |
| **MediaPipe Hands + Particle System** | https://codepen.io/steveg3003/pen/gOgbrGq | MediaPipe | Confirmed live |

### Fire / Smoke / Atmospheric
| Demo | URL | Tech | Notes |
|------|-----|------|-------|
| **Hand Fire Particles (brunoimbrizi)** | https://codepen.io/brunoimbrizi/pen/VwOaBrm | Three.js + MediaPipe | Fire/smoke from fingers |
| **Hand Tracking Fireworks** | https://codepen.io/tmrDevelops/pen/abKbKGM | MediaPipe | Fireworks from fingertips |
| **Glitter Hand Trail** | https://codepen.io/vsync/pen/oNjGjRj | MediaPipe | Glitter/sparkle trail |

### Full Production Demos
| Demo | URL | Tech | Notes |
|------|-----|------|-------|
| **Semi-Conductor** | https://semiconductor.withgoogle.com/ | TF.js | Conduct orchestra with hands, Google Creative Lab |
| **KalidoFace 3D** | https://kalidoface.com/3d | MediaPipe + Three.js | Full body + hands → 3D avatar |

### Finger Painting / Drawing
| Demo | URL | Tech | Notes |
|------|-----|------|-------|
| **Finger Painting ML** | https://finger-painting-ml.glitch.me/ | TF.js | Draw with index finger |
| **ml5 Handpose Brush** | https://ml5-handpose-brush.glitch.me/ | ml5.js | Brush strokes follow hand |
| **Finger Painting p5** | https://editor.p5js.org/ima_ml/sketches/OAFdVFv3 | ml5 + p5.js | In-browser editable |

### Reference / Technical
| Demo | URL | Tech | Notes |
|------|-----|------|-------|
| **TF.js Multi-Hand Pose** | https://storage.googleapis.com/tfjs-models/demos/hand-pose-detection/index.html | TF.js + MediaPipe | Official, skeleton overlay |
| **MediaPipe Studio** | https://mediapipe-studio.webapps.google.com/demo/hand-landmarker | MediaPipe | Official Google demo |
| **ml5 HandPose Video** | https://editor.p5js.org/ml5/sketches/HandPose_Video | ml5 + p5.js | Editable in browser |

---

## Notes
- CodePen demos: confirmed HTML 200 with MediaPipe/TF.js script tags
- Glitch demos: some go offline (project deletion) — check before recommending
- Netlify/Vercel student projects: ephemeral, often offline; avoid recommending without live check
- Semi-Conductor and KalidoFace are the most polished end-user-facing demos
- For "TouchDesigner feel" → crnacura flow field + brunoimbrizi fire are closest aesthetically

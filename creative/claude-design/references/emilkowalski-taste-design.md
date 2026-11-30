# design-taste-lab: Extracting Design Taste into AI-Ready Specs

`design-taste-lab` (Next.js + TypeScript + Claude/GPT) turns personal visual preferences into a structured 12-section Markdown spec that AI tools can consume directly.

## What It Does

Replaces vague descriptions ("airy spacing") with precise values — exact hex colors, named fonts, pixel spacing units — and generates a ready-to-paste AI system prompt for Claude/GPT UI generation.

## 6 Extraction Methods

| Method | How |
|---|---|
| Upload design samples | Analyze existing work |
| Spot the flaws | Identify what looks "off" in examples |
| Style spectrum drag | Drag between opposites (minimal↔maximal, warm↔cool) |
| Parse website URLs | Extract style tokens from live sites |
| A/B comparison | Pick between pairs |
| Direct questionnaire | Answer style preference questions |

## Output Format (12 Sections)

1. Visual Identity Overview
2. Color Palette (exact hex values)
3. Typography (named fonts + size/weight/spacing values)
4. Spacing & Layout (pixel values, grid system)
5. Borders & Shapes (border-radius, stroke widths)
6. Shadows & Depth (box-shadow values)
7. Motion & Animation (duration, easing)
8. Iconography Style
9. Imagery & Illustration
10. Component Patterns (buttons, cards, inputs)
11. Do's and Don'ts
12. AI System Prompt (paste-ready prefix for Claude/GPT)

## Tech Stack

- Next.js + TypeScript + Tailwind CSS
- Vercel AI SDK (Claude / GPT analysis)
- `design-taste-lab` CLI or web app

## When to Use

- Before starting a new design project — extract taste first, then use the spec as the Claude/GPT system prompt
- When the user wants to "teach" their design preferences to an AI tool
- When vague feedback ("make it more premium") needs to become precise tokens
- Combine with Emil Kowalski's animation principles (this skill) for both visual identity AND motion quality

# GitHub Pages Deployment — Vite + React

Pitfalls and fixes discovered deploying a Vite/React app to GitHub Pages via GitHub Actions.

## Workflow file

```yaml
# .github/workflows/deploy.yml
name: Deploy to GitHub Pages

on:
  push:
    branches: [main]

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-pages-artifact@v3
        with:
          path: ./dist

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
```

## Required vite.config.ts change

```ts
export default defineConfig({
  base: '/REPO-NAME/',   // ← must match GitHub repo name exactly
  // ...rest of config
})
```

Without `base`, assets will 404 on GitHub Pages (they're served under `/repo-name/assets/...`).

## Checklist before first deploy

1. **PAT scopes**: token must have both `repo` AND `workflow` scopes to push the workflow file.
2. **package-lock.json**: must be committed — `npm ci` (used in CI) fails without it.
3. **GitHub Pages source**: go to Settings → Pages → Source → set to **GitHub Actions** (not branch).
4. **TypeScript strictness**: `noUnusedLocals: true` in tsconfig causes CI build failures if there are any unused variables — either fix them or set to `false`.
5. **Local build passes first**: always run `npm run build` locally before pushing to CI.

## Pitfall: workflow YAML push needs `workflow` scope

The GitHub API rejects pushing `.github/workflows/*.yml` via HTTPS with a PAT that lacks `workflow` scope. Error is not obvious. Always generate PAT with both `repo` + `workflow`.

## Pitfall: `npm ci` vs `npm install` in CI

`npm ci` requires `package-lock.json` to exist and match `package.json`. If `package-lock.json` is gitignored or not committed, CI fails. Fix: commit it.

## Pitfall: `noUnusedLocals` TS error breaks CI

Local `vite dev` may not enforce TS errors but `vite build` (run in CI) does. `noUnusedLocals: true` + any unused variable → exit code 2 → CI fails. Options:
- Delete/prefix the unused variable with `_`
- Set `noUnusedLocals: false` in `tsconfig.app.json`

## Static-only deploy (no build step)

When the project already has a `static/` (or `public/`) folder with ready-to-serve files and no build is needed (e.g. Python/FastAPI projects with a plain HTML frontend), use a simpler single-job workflow:

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches: [main]

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  deploy:
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      - name: Upload Pages artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: ./static    # adjust to actual folder
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

No `vite.config.ts` `base` change needed for static-only deploys (no bundler involved).

**Caveat**: if the static JS makes `fetch()` or WebSocket calls to the backend, those will fail on Pages — only the visual shell will render. Check with:
```bash
grep -n "fetch\|WebSocket\|ws:/\|/api" static/*.js | head -20
```

## Pitfall: GitHub Pages not enabled → 404 on first deploy

If the user hasn't enabled GitHub Pages before the workflow runs, `actions/deploy-pages` fails with:

```
Error: Failed to create deployment (status: 404)
Ensure GitHub Pages has been enabled: https://github.com/<owner>/<repo>/settings/pages
```

**Fix**: user must go to Settings → Pages → Source → **GitHub Actions** → Save. Do this *before* the first push, or re-run the failed workflow after enabling it. The error message includes the exact settings URL — copy it for the user.

## Retrigger a failed/stale deployment

When a Pages Action failed (e.g. because Pages wasn't enabled yet) and you want to retrigger it without changing any code, use an empty commit:

```bash
git commit --allow-empty -m "chore: trigger GitHub Pages deploy"
git push origin main
```

This is faster and cleaner than force-pushing or editing a file just to generate a commit.

## Preview URL pattern

`https://<github-username>.github.io/<repo-name>/`

## Individual page URLs

For repos that deploy a `static/` folder, each HTML file gets its own URL:

```
https://<user>.github.io/<repo>/          → static/index.html
https://<user>.github.io/<repo>/mind-exhibit.html
https://<user>.github.io/<repo>/deep-night-chain.html
```

Useful when the repo contains multiple standalone HTML pages (exhibition modes, sub-experiences).

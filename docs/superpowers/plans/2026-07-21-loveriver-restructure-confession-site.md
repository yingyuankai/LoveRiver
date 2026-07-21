# LoveRiver Restructure and Confession Site Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the existing Codex dating coach Skill under `skills/` and add a clean, photo-free, read-only Chinese first-confession website deployed through GitHub Pages.

**Architecture:** Keep the Skill and frontend as independent repository units. The frontend is a static Vite + React + TypeScript application whose only content source is a typed `confession.ts` file; presentational components receive immutable props and perform no networking or persistence. GitHub Actions gates Pages deployment on Skill tests, frontend type checking, component tests, and a production build.

**Tech Stack:** Python 3 standard-library `unittest`; Node.js >=22.12.0; npm; Vite 7; React 19; TypeScript 5; Vitest 3; React Testing Library; GitHub Pages Actions.

## Global Constraints

- Preserve the behavior and content of `dating-action-coach`; only move it to `skills/dating-action-coach/`.
- Keep the website completely static: no backend, database, login, analytics, response collection, browser storage, cookies, or network requests.
- Use no photos, galleries, fabricated timelines, shared-memory claims, music, particle effects, theme switchers, or online fonts.
- Keep all personalized copy in `frontend/src/content/confession.ts`.
- The page is read-only: no form, answer buttons, or submission controls; responses happen later through WeChat or in person.
- Use a deep navy hero, warm-white body, one muted rose accent, an 8px spacing system, strict alignment, narrow text measure, and generous whitespace.
- Limit motion to subtle reveal and smooth scrolling, and disable nonessential motion under `prefers-reduced-motion: reduce`.
- Deploy the project site at the `/LoveRiver/` base path using GitHub Pages after all checks pass.

---

## Planned File Map

```text
.github/workflows/deploy-pages.yml       # CI and Pages deployment
.gitignore                               # local visual-companion and frontend artifacts
README.md                                # repository, Skill, customization, and deployment guide
skills/dating-action-coach/**            # existing Skill, moved without content changes
frontend/README.md                       # frontend commands and customization guide
frontend/index.html                      # root mount and non-visible shell placeholders
frontend/package.json                    # frontend dependencies and scripts
frontend/package-lock.json               # reproducible dependency resolution via registry.npmjs.org
frontend/tsconfig.json                    # strict TypeScript settings
frontend/vite.config.ts                  # React, escaped shell transform, Vitest, and /LoveRiver/ base
frontend/tests/setup.ts                  # jest-dom test setup
frontend/tests/vite-config.test.ts        # Pages base path and escaped shell transform assertions
frontend/src/content/confession.ts        # typed copy and validation
frontend/src/content/confession.test.ts   # content completeness tests
frontend/src/lib/applyMetadata.ts         # document metadata adapter
frontend/src/lib/applyMetadata.test.ts    # metadata adapter tests
frontend/src/lib/confessionShellHtml.ts   # escaped build-time shell injection
frontend/src/components/Hero.tsx          # opening and page-scroll link
frontend/src/components/IntentStatement.tsx
frontend/src/components/ReasonList.tsx
frontend/src/components/Invitation.tsx
frontend/src/components/Closing.tsx
frontend/src/App.tsx                      # semantic composition only
frontend/src/App.test.tsx                 # complete ordered content, semantics, and read-only tests
frontend/src/main.tsx                     # metadata application and React mount
frontend/src/styles/global.css            # visual system and responsive behavior
frontend/src/styles/global.test.ts        # WCAG AA token contrast regression test
```

The document-shell contract is also single-source: `ConfessionContent['shell']` owns `title`, `description`, and `noscript`; `hero.continueLabel` owns the scroll-link label. `index.html` contains only empty/comment placeholders. `confessionShellHtml(confession.shell)` is a Vite `transformIndexHtml` plugin that escapes `&`, `<`, `>`, `"`, and `'` before injection and fails when a placeholder is absent. `tests/vite-config.test.ts` exercises the actual configured plugin with hostile fixture characters. The App acceptance test checks intent and invitation headings/bodies and their order relative to reasons and closing content. `src/styles/global.test.ts` reads `global.css` and calculates WCAG contrast ratios for normal-text tokens.

### Task 1: Move the Skill Without Behavioral Changes

**Files:**
- Create: `.gitignore`
- Move: `dating-action-coach/` → `skills/dating-action-coach/`
- Test: `skills/dating-action-coach/scripts/test_dating_store.py`

**Interfaces:**
- Consumes: the existing root-level `dating-action-coach` directory at commit `c3261ca`.
- Produces: an unchanged Skill at `skills/dating-action-coach/` and a clean location for `frontend/` artifacts.

- [ ] **Step 1: Record the baseline Skill test result**

Run:

```bash
/usr/bin/python3 dating-action-coach/scripts/test_dating_store.py
```

Expected: `Ran 19 tests` followed by `OK`.

- [ ] **Step 2: Add repository ignores**

Create `.gitignore` with exactly:

```gitignore
.superpowers/
frontend/node_modules/
frontend/dist/
frontend/coverage/
```

- [ ] **Step 3: Move the Skill using Git-aware operations**

Run:

```bash
mkdir -p skills
git mv dating-action-coach skills/dating-action-coach
```

Expected: `git status --short` reports renames under `skills/dating-action-coach/` and no deletions without matching additions.

- [ ] **Step 4: Verify the moved Skill**

Run:

```bash
/usr/bin/python3 skills/dating-action-coach/scripts/test_dating_store.py
/usr/bin/python3 /Users/bard/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/dating-action-coach
```

Expected: all 19 unit tests pass and the validator prints `Skill is valid!`.

- [ ] **Step 5: Confirm the move did not modify file contents**

Run:

```bash
git diff --summary
git diff --no-renames -- skills/dating-action-coach
```

Expected: the summary consists of renames plus `.gitignore`; the second command produces no content diff for the moved Skill files.

- [ ] **Step 6: Commit the repository organization**

```bash
git add .gitignore skills
git commit -m "refactor: organize Codex skills under skills directory"
```

### Task 2: Establish the Typed Frontend Content Boundary

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/package-lock.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tests/setup.ts`
- Create: `frontend/tests/vite-config.test.ts`
- Create: `frontend/index.html`
- Create: `frontend/src/content/confession.test.ts`
- Create: `frontend/src/content/confession.ts`
- Create: `frontend/src/lib/confessionShellHtml.ts`

**Interfaces:**
- Consumes: no frontend code; this task establishes the package boundary.
- Produces: `ConfessionContent`, `ConfessionDraft`, `Reason`, `validateConfession(content): string[]`, `confession`, and the escaping `confessionShellHtml(shell)` Vite plugin for all later tasks. The `shell` fields and `hero.continueLabel` are validated as non-empty.

- [ ] **Step 1: Create the package and tool configuration**

Create `frontend/package.json`:

```json
{
  "name": "loveriver-confession",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc --noEmit && vite build",
    "preview": "vite preview",
    "typecheck": "tsc --noEmit",
    "test": "vitest run",
    "test:watch": "vitest"
  },
  "dependencies": {
    "react": "19.1.1",
    "react-dom": "19.1.1"
  },
  "devDependencies": {
    "@testing-library/jest-dom": "6.8.0",
    "@testing-library/react": "16.3.0",
    "@types/react": "19.1.10",
    "@types/react-dom": "19.1.7",
    "@vitejs/plugin-react": "5.0.2",
    "jsdom": "26.1.0",
    "typescript": "5.9.2",
    "vite": "7.1.2",
    "vitest": "3.2.4"
  },
  "engines": {
    "node": ">=22.12.0"
  }
}
```

Create `frontend/tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "useDefineForClassFields": true,
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "allowJs": false,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "allowSyntheticDefaultImports": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "types": ["vitest/globals", "@testing-library/jest-dom"]
  },
  "include": ["src", "tests", "vite.config.ts"]
}
```

Create `frontend/vite.config.ts`:

```ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'
import { confession } from './src/content/confession'
import { confessionShellHtml } from './src/lib/confessionShellHtml'

export default defineConfig({
  base: '/LoveRiver/',
  plugins: [react(), confessionShellHtml(confession.shell)],
  test: {
    environment: 'jsdom',
    setupFiles: './tests/setup.ts',
    css: true,
  },
})
```

Create `frontend/tests/setup.ts`:

```ts
import '@testing-library/jest-dom/vitest'
```

Create `frontend/index.html`:

```html
<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="" /><!-- confession-shell:description -->
    <meta name="theme-color" content="#182238" />
    <title><!-- confession-shell:title --></title>
  </head>
  <body>
    <div id="root"></div>
    <noscript><!-- confession-shell:noscript --></noscript>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

Run `cd frontend && npm install --registry=https://registry.npmjs.org/` to create `package-lock.json` from the exact versions above. Confirm every npm tarball `resolved` URL uses `https://registry.npmjs.org/`.

- [ ] **Step 2: Write failing content-validation tests**

Create `frontend/src/content/confession.test.ts`:

```ts
import { describe, expect, it } from 'vitest'
import {
  confession,
  type ConfessionDraft,
  validateConfession,
} from './confession'

describe('confession content', () => {
  it('ships with complete copy and exactly three reasons', () => {
    expect(validateConfession(confession)).toEqual([])
    expect(confession.reasons).toHaveLength(3)
  })

  it('keeps the reason section copy in the content configuration', () => {
    expect(confession.reasonSection).toEqual({
      eyebrow: '真实、简单，也不预设以后',
      title: '我想说的三件小事',
    })
  })

  it('reports empty fields and the wrong reason count', () => {
    const invalid: ConfessionDraft = {
      ...confession,
      recipient: '   ',
      reasons: confession.reasons.slice(0, 2),
    }

    expect(validateConfession(invalid)).toEqual([
      'recipient must not be empty',
      'reasons must contain exactly 3 items',
    ])
  })
})
```

- [ ] **Step 3: Run the test and verify it fails**

Run:

```bash
cd frontend
npm test -- src/content/confession.test.ts
```

Expected: FAIL because `./confession` does not exist.

- [ ] **Step 4: Implement the typed configuration and validator**

Create `frontend/src/content/confession.ts`:

```ts
export type ReasonKey = 'appreciation' | 'honesty' | 'respect'

export type Reason = Readonly<{
  key: ReasonKey
  marker: '01' | '02' | '03'
  label: string
  title: string
  body: string
}>

export type ConfessionContent = Readonly<{
  shell: Readonly<{ title: string; description: string; noscript: string }>
  recipient: string
  hero: Readonly<{ eyebrow: string; title: string; opening: string; continueLabel: string }>
  intent: Readonly<{ eyebrow: string; title: string; body: string }>
  reasonSection: Readonly<{ eyebrow: string; title: string }>
  reasons: readonly [Reason, Reason, Reason]
  invitation: Readonly<{ eyebrow: string; title: string; body: string }>
  closing: Readonly<{ responseHint: string; signature: string }>
}>

export type ConfessionDraft = Omit<ConfessionContent, 'reasons'> & {
  readonly reasons: readonly Reason[]
}

export function validateConfession(content: ConfessionDraft): string[] {
  const fields: ReadonlyArray<readonly [string, string]> = [
    ['shell.title', content.shell.title],
    ['shell.description', content.shell.description],
    ['shell.noscript', content.shell.noscript],
    ['recipient', content.recipient],
    ['hero.eyebrow', content.hero.eyebrow],
    ['hero.title', content.hero.title],
    ['hero.opening', content.hero.opening],
    ['hero.continueLabel', content.hero.continueLabel],
    ['intent.eyebrow', content.intent.eyebrow],
    ['intent.title', content.intent.title],
    ['intent.body', content.intent.body],
    ['reasonSection.eyebrow', content.reasonSection.eyebrow],
    ['reasonSection.title', content.reasonSection.title],
    ['invitation.eyebrow', content.invitation.eyebrow],
    ['invitation.title', content.invitation.title],
    ['invitation.body', content.invitation.body],
    ['closing.responseHint', content.closing.responseHint],
    ['closing.signature', content.closing.signature],
  ]

  const errors = fields
    .filter(([, value]) => value.trim().length === 0)
    .map(([name]) => `${name} must not be empty`)

  if (content.reasons.length !== 3) {
    errors.push('reasons must contain exactly 3 items')
  }

  content.reasons.forEach((reason, index) => {
    for (const [name, value] of [
      ['label', reason.label],
      ['title', reason.title],
      ['body', reason.body],
    ] as const) {
      if (value.trim().length === 0) {
        errors.push(`reasons[${index}].${name} must not be empty`)
      }
    }
  })

  return errors
}

export const confession = {
  shell: {
    title: '想把喜欢，安静地说给你听',
    description: '一封真诚、克制，也不催促答案的信。',
    noscript: '请启用 JavaScript 阅读这封信；页面不会收集或发送你的任何信息。',
  },
  recipient: '给你',
  hero: {
    eyebrow: '第一次，我想认真说出喜欢',
    title: '想把喜欢，安静地说给你听',
    opening: '不预设我们的以后，也不催促一个答案。只是想诚实地告诉你：我想更认真地认识你。',
    continueLabel: '继续阅读',
  },
  intent: {
    eyebrow: '关于这份喜欢',
    title: '我想认真地靠近一点',
    body: '这不是一份要求你立即回应的期待。它只是一次清楚、坦诚的表达，也把选择和节奏完整地留给你。',
  },
  reasonSection: {
    eyebrow: '真实、简单，也不预设以后',
    title: '我想说的三件小事',
  },
  reasons: [
    {
      key: 'appreciation',
      marker: '01',
      label: '欣赏',
      title: '我喜欢与你相处时的感觉',
      body: '和你说话时，我会感到放松，也会自然地想多了解你一点。这份欣赏来自真实的相处，而不是想象出来的故事。',
    },
    {
      key: 'honesty',
      marker: '02',
      label: '坦诚',
      title: '我想认真地认识你更多',
      body: '我不想用遥远的承诺包装此刻，只想把自己的心意说清楚：如果你愿意，我希望我们能多一些了解彼此的机会。',
    },
    {
      key: 'respect',
      marker: '03',
      label: '尊重',
      title: '你的感受，比答案更重要',
      body: '你不需要马上回答，也不用因为这封信承担压力。无论你的选择是什么，我都会认真尊重。',
    },
  ],
  invitation: {
    eyebrow: '如果你也愿意',
    title: '找一个轻松的时间见面吧',
    body: '我们可以一起喝杯咖啡，或者安静地散散步。只是多认识彼此一点，不需要预先定义什么。',
  },
  closing: {
    responseHint: '不用现在回答。等你觉得合适时，可以在微信上告诉我，或者下次见面时再说。',
    signature: '一个想认真认识你的人',
  },
} as const satisfies ConfessionContent
```

- [ ] **Step 5: Run content tests and type checking**

Run:

```bash
cd frontend
npm test -- src/content/confession.test.ts
npm run typecheck
```

Expected: all content-validation tests pass and TypeScript exits with code 0; after the shell follow-up below, the Vite transform tests also pass.

The final shell-content RED/GREEN cycle extends this step: first add a failing `vite-config.test.ts` assertion that locates the configured `confession-shell-html` plugin, passes hostile `<`, `>`, `&`, quote, and apostrophe fixture values through `transformIndexHtml`, and expects escaped title, description, and `noscript` output. Then implement `confessionShellHtml(confession.shell)`, replace visible `index.html` fallbacks with the documented comment/empty placeholders, and rerun both Vite and content-validation tests to GREEN. The transform must throw if any expected placeholder is missing.

- [ ] **Step 6: Commit the typed frontend foundation**

```bash
git add frontend
git commit -m "feat: add typed confession content foundation"
```

### Task 3: Render the Semantic Read-Only Page

**Files:**
- Create: `frontend/src/lib/applyMetadata.test.ts`
- Create: `frontend/src/lib/applyMetadata.ts`
- Create: `frontend/src/App.test.tsx`
- Create: `frontend/src/components/Hero.tsx`
- Create: `frontend/src/components/IntentStatement.tsx`
- Create: `frontend/src/components/ReasonList.tsx`
- Create: `frontend/src/components/Invitation.tsx`
- Create: `frontend/src/components/Closing.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/main.tsx`

**Interfaces:**
- Consumes: `ConfessionContent`, `Reason`, and `confession` from Task 2.
- Produces: `applyMetadata(shell)`, five presentational components, and a semantic `App` with no forms or response controls. Hero receives `continueLabel` through props; no presentational component owns user-facing copy.

The following is an excerpt of the existing Task 2 content contract and fixture, provided only as Task 3 integration context. Do not create a second `ConfessionContent` type or `confession` fixture in this task:

```ts
export type ConfessionContent = Readonly<{
  reasonSection: Readonly<{ eyebrow: string; title: string }>
  reasons: readonly [Reason, Reason, Reason]
}>

export const confession = {
  reasonSection: {
    eyebrow: '真实、简单，也不预设以后',
    title: '我想说的三件小事',
  },
} as const satisfies Pick<ConfessionContent, 'reasonSection'>
```

Pass these strings from `content.reasonSection` to `ReasonList`; do not hard-code either section heading in a presentational component.

- [ ] **Step 1: Write failing metadata and page tests**

Create `frontend/src/lib/applyMetadata.test.ts`:

```ts
import { describe, expect, it } from 'vitest'
import { applyMetadata } from './applyMetadata'

describe('applyMetadata', () => {
  it('updates the title and description', () => {
    document.head.innerHTML = '<meta name="description" content="old" />'
    applyMetadata({ title: '新标题', description: '新描述' })
    expect(document.title).toBe('新标题')
    expect(document.querySelector('meta[name="description"]')).toHaveAttribute(
      'content',
      '新描述',
    )
  })
})
```

Create `frontend/src/App.test.tsx`:

```tsx
import { render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { App } from './App'
import { confession } from './content/confession'

describe('App', () => {
  it('renders the complete confession in semantic order', () => {
    render(<App content={confession} />)
    expect(screen.getByRole('heading', { level: 1, name: confession.hero.title })).toBeVisible()
    expect(screen.getByText(confession.recipient)).toBeVisible()

    const main = screen.getByRole('main')
    const intentHeading = within(main).getByRole('heading', { name: confession.intent.title })
    const intentBody = within(main).getByText(confession.intent.body)
    expect(intentHeading).toBeVisible()
    expect(intentBody).toBeVisible()

    const firstReasonHeading = within(main).getByRole('heading', {
      name: confession.reasons[0].title,
    })
    for (const reason of confession.reasons) {
      expect(within(main).getByRole('heading', { name: reason.title })).toBeVisible()
      expect(within(main).getByText(reason.body)).toBeVisible()
    }

    const invitationHeading = within(main).getByRole('heading', {
      name: confession.invitation.title,
    })
    const invitationBody = within(main).getByText(confession.invitation.body)
    const closing = screen.getByRole('contentinfo')
    const closingResponse = within(closing).getByText(confession.closing.responseHint)
    expect(invitationHeading).toBeVisible()
    expect(invitationBody).toBeVisible()
    expect(closing).toHaveTextContent(confession.closing.responseHint)
    expect(closing).toHaveTextContent(confession.closing.signature)

    expect(intentHeading.compareDocumentPosition(firstReasonHeading)).toBe(
      Node.DOCUMENT_POSITION_FOLLOWING,
    )
    expect(
      within(main).getByText(confession.reasons[2].body).compareDocumentPosition(invitationHeading),
    ).toBe(Node.DOCUMENT_POSITION_FOLLOWING)
    expect(invitationBody.compareDocumentPosition(closingResponse)).toBe(Node.DOCUMENT_POSITION_FOLLOWING)
  })

  it('is read-only and only offers an in-page continue link', () => {
    render(<App content={confession} />)
    expect(document.querySelector('form')).not.toBeInTheDocument()
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: confession.hero.continueLabel })).toHaveAttribute('href', '#letter')
  })
})
```

- [ ] **Step 2: Run the tests and verify they fail**

Run:

```bash
cd frontend
npm test -- src/lib/applyMetadata.test.ts src/App.test.tsx
```

Expected: FAIL because `applyMetadata` and `App` do not exist.

- [ ] **Step 3: Implement metadata and focused components**

Create `frontend/src/lib/applyMetadata.ts`:

```ts
type Metadata = Readonly<{ title: string; description: string }>

export function applyMetadata(meta: Metadata): void {
  document.title = meta.title
  document
    .querySelector<HTMLMetaElement>('meta[name="description"]')
    ?.setAttribute('content', meta.description)
}
```

Create `frontend/src/components/Hero.tsx`:

```tsx
type HeroProps = Readonly<{
  recipient: string
  eyebrow: string
  title: string
  opening: string
  continueLabel: string
}>

export function Hero({ recipient, eyebrow, title, opening, continueLabel }: HeroProps) {
  return (
    <header className="hero">
      <div className="hero__orb" aria-hidden="true" />
      <p className="hero__recipient">{recipient}</p>
      <div className="hero__content reveal">
        <p className="eyebrow eyebrow--light">{eyebrow}</p>
        <h1>{title}</h1>
        <span className="hero__rule" aria-hidden="true" />
        <p className="hero__opening">{opening}</p>
        <a className="hero__continue" href="#letter">{continueLabel}</a>
      </div>
    </header>
  )
}
```

Create `frontend/src/components/IntentStatement.tsx`:

```tsx
type IntentStatementProps = Readonly<{
  eyebrow: string
  title: string
  body: string
}>

export function IntentStatement({ eyebrow, title, body }: IntentStatementProps) {
  return (
    <section className="section section--center reveal" aria-labelledby="intent-title">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="intent-title">{title}</h2>
      <p className="body-copy">{body}</p>
    </section>
  )
}
```

Create `frontend/src/components/ReasonList.tsx`:

```tsx
import type { Reason } from '../content/confession'

type ReasonListProps = Readonly<{
  eyebrow: string
  title: string
  reasons: readonly Reason[]
}>

export function ReasonList({ eyebrow, title, reasons }: ReasonListProps) {
  return (
    <section className="section reveal" aria-labelledby="reasons-title">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="reasons-title">{title}</h2>
      <ol className="reason-list">
        {reasons.map((reason) => (
          <li className="reason" key={reason.key}>
            <div className="reason__label">
              <span>{reason.marker}</span>
              <span>{reason.label}</span>
            </div>
            <div>
              <h3>{reason.title}</h3>
              <p>{reason.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}
```

Create `frontend/src/components/Invitation.tsx`:

```tsx
type InvitationProps = Readonly<{
  eyebrow: string
  title: string
  body: string
}>

export function Invitation({ eyebrow, title, body }: InvitationProps) {
  return (
    <section className="section section--invitation reveal" aria-labelledby="invitation-title">
      <p className="eyebrow">{eyebrow}</p>
      <h2 id="invitation-title">{title}</h2>
      <p className="body-copy">{body}</p>
    </section>
  )
}
```

Create `frontend/src/components/Closing.tsx`:

```tsx
type ClosingProps = Readonly<{
  responseHint: string
  signature: string
}>

export function Closing({ responseHint, signature }: ClosingProps) {
  return (
    <footer className="closing reveal">
      <p>{responseHint}</p>
      <p className="closing__signature">—— {signature}</p>
    </footer>
  )
}
```

- [ ] **Step 4: Compose the page and mount it**

Create `frontend/src/App.tsx`:

```tsx
import { Closing } from './components/Closing'
import { Hero } from './components/Hero'
import { IntentStatement } from './components/IntentStatement'
import { Invitation } from './components/Invitation'
import { ReasonList } from './components/ReasonList'
import type { ConfessionContent } from './content/confession'

type AppProps = Readonly<{ content: ConfessionContent }>

export function App({ content }: AppProps) {
  return (
    <div className="site-shell">
      <Hero recipient={content.recipient} {...content.hero} />
      <main id="letter">
        <IntentStatement {...content.intent} />
        <ReasonList {...content.reasonSection} reasons={content.reasons} />
        <Invitation {...content.invitation} />
      </main>
      <Closing {...content.closing} />
    </div>
  )
}
```

Create `frontend/src/main.tsx`:

```tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'
import { confession, validateConfession } from './content/confession'
import { applyMetadata } from './lib/applyMetadata'
import './styles/global.css'

const errors = validateConfession(confession)
if (errors.length > 0) {
  throw new Error(`Invalid confession content: ${errors.join('; ')}`)
}

applyMetadata(confession.shell)

const root = document.getElementById('root')
if (!root) {
  throw new Error('Missing #root element')
}

createRoot(root).render(
  <StrictMode>
    <App content={confession} />
  </StrictMode>,
)
```

Create the empty file `frontend/src/styles/global.css` so the import resolves; Task 4 fills it.

- [ ] **Step 5: Run focused and full frontend tests**

Run:

```bash
cd frontend
npm test -- src/lib/applyMetadata.test.ts src/App.test.tsx
npm test
npm run typecheck
```

Expected: all tests pass and TypeScript exits with code 0.

- [ ] **Step 6: Commit the semantic page**

```bash
git add frontend/src frontend/index.html
git commit -m "feat: render semantic read-only confession page"
```

### Task 4: Apply the Clean Responsive Visual System

**Files:**
- Modify: `frontend/src/styles/global.css`
- Create: `frontend/src/styles/global.test.ts`

**Interfaces:**
- Consumes: the class names and semantic structure from Task 3.
- Produces: the approved navy, warm-white, muted-rose responsive design with reduced-motion behavior, plus a regression test that reads the real CSS and calculates token contrast against `--warm-white`.

Before changing the two text tokens, add and run the contrast test to capture RED against the previous muted/rose values (about 4.21:1 and 4.05:1). Then apply the AA-compliant values in the snippet below and rerun to GREEN (both at least 4.5:1).

- [ ] **Step 1: Add the complete visual system**

Replace `frontend/src/styles/global.css` with:

```css
:root {
  color: #303b39;
  background: #fbfaf7;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  font-synthesis: none;
  text-rendering: optimizeLegibility;
  --navy-900: #182238;
  --navy-700: #29364c;
  --warm-white: #fbfaf7;
  --ink: #303b39;
  --muted: #6d7471;
  --rose: #986660;
  --line: #dedbd5;
  --serif: Georgia, "Songti SC", "STSong", "SimSun", serif;
}

* {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
  background: var(--warm-white);
}

body {
  margin: 0;
  min-width: 320px;
  min-height: 100vh;
  color: var(--ink);
  background: var(--warm-white);
}

a {
  color: inherit;
}

.site-shell {
  min-height: 100vh;
  overflow: hidden;
}

.hero {
  position: relative;
  display: grid;
  min-height: min(760px, 100svh);
  place-items: center;
  overflow: hidden;
  padding: 72px 24px 104px;
  color: #fff;
  background: linear-gradient(180deg, var(--navy-900) 0%, var(--navy-700) 72%, #354156 100%);
}

.hero::after {
  position: absolute;
  right: -12%;
  bottom: -210px;
  left: -12%;
  height: 300px;
  border-radius: 50% 50% 0 0;
  background: var(--warm-white);
  content: "";
}

.hero__orb {
  position: absolute;
  top: 68px;
  left: 50%;
  width: min(320px, 74vw);
  aspect-ratio: 1;
  transform: translateX(-50%);
  border: 1px solid rgb(255 255 255 / 10%);
  border-radius: 50%;
  box-shadow: inset 0 0 0 44px rgb(229 194 183 / 3%);
}

.hero__recipient {
  position: absolute;
  top: 24px;
  left: 28px;
  margin: 0;
  color: #d8dce5;
  font-size: 0.75rem;
  letter-spacing: 0.2em;
}

.hero__content {
  position: relative;
  z-index: 1;
  width: min(680px, 100%);
  text-align: center;
}

.hero h1,
.section h2,
.reason h3 {
  font-family: var(--serif);
  font-weight: 400;
}

.hero h1 {
  max-width: 12em;
  margin: 20px auto 0;
  font-size: clamp(2.6rem, 7vw, 4.75rem);
  line-height: 1.18;
  letter-spacing: 0.02em;
}

.eyebrow {
  margin: 0 0 16px;
  color: var(--rose);
  font-size: 0.75rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.eyebrow--light {
  color: #e6c9c0;
}

.hero__rule {
  display: block;
  width: 32px;
  height: 1px;
  margin: 28px auto 22px;
  background: #e5c2b7;
}

.hero__opening {
  max-width: 48em;
  margin: 0 auto;
  color: #e8ebf0;
  font-size: 0.98rem;
  line-height: 2;
}

.hero__continue {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  margin-top: 32px;
  padding: 0 24px;
  border: 1px solid rgb(255 255 255 / 48%);
  border-radius: 999px;
  font-size: 0.78rem;
  letter-spacing: 0.08em;
  text-decoration: none;
  transition: background-color 180ms ease, border-color 180ms ease;
}

.hero__continue:hover {
  border-color: #fff;
  background: rgb(255 255 255 / 8%);
}

.hero__continue:focus-visible {
  outline: 3px solid #e5c2b7;
  outline-offset: 4px;
}

main {
  width: min(760px, calc(100% - 40px));
  margin: 0 auto;
}

.section {
  padding: 88px 0;
  border-bottom: 1px solid var(--line);
}

.section--center,
.section--invitation {
  max-width: 640px;
  margin: 0 auto;
  text-align: center;
}

.section h2 {
  margin: 0;
  color: var(--ink);
  font-size: clamp(2rem, 5vw, 3rem);
  line-height: 1.35;
}

.body-copy {
  max-width: 43em;
  margin: 22px auto 0;
  color: var(--muted);
  font-size: 1rem;
  line-height: 2;
}

.reason-list {
  margin: 40px 0 0;
  padding: 0;
  border-top: 1px solid var(--line);
  list-style: none;
}

.reason {
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 32px;
  padding: 32px 0;
  border-bottom: 1px solid var(--line);
}

.reason__label {
  display: flex;
  gap: 10px;
  align-items: baseline;
  padding-top: 4px;
  color: var(--rose);
  font-size: 0.75rem;
  letter-spacing: 0.12em;
}

.reason h3 {
  margin: 0;
  font-size: clamp(1.45rem, 3vw, 1.85rem);
  line-height: 1.45;
}

.reason p {
  margin: 12px 0 0;
  color: var(--muted);
  line-height: 1.95;
}

.section--invitation {
  border-bottom: 0;
}

.closing {
  padding: 16px 24px 88px;
  color: var(--muted);
  text-align: center;
}

.closing p {
  max-width: 42em;
  margin: 0 auto;
  line-height: 1.9;
}

.closing__signature {
  padding-top: 24px;
  color: var(--ink);
  font-family: var(--serif);
  font-size: 1.05rem;
}

.reveal {
  animation: reveal 700ms ease both;
}

@keyframes reveal {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 640px) {
  .hero {
    min-height: 700px;
    padding: 72px 20px 96px;
  }

  .hero__recipient {
    left: 20px;
  }

  main {
    width: min(100% - 32px, 760px);
  }

  .section {
    padding: 64px 0;
  }

  .reason {
    grid-template-columns: 1fr;
    gap: 14px;
    padding: 28px 0;
  }

  .closing {
    padding: 8px 20px 64px;
  }
}

@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

- [ ] **Step 2: Verify the production build**

Run:

```bash
cd frontend
npm run build
```

Expected: TypeScript passes and Vite creates `frontend/dist` without errors.

- [ ] **Step 3: Perform desktop and mobile browser smoke checks**

Run `npm run dev -- --host 127.0.0.1`, open the printed `/LoveRiver/` URL, and inspect at approximately 1440×900 and 390×844. Verify:

- no horizontal overflow;
- the hero remains legible and the continue link scrolls to `#letter`;
- all three reasons appear in order;
- no photo, form, answer button, or network-dependent font appears;
- keyboard focus is visible on the continue link;
- emulated reduced motion removes the reveal transition.

- [ ] **Step 4: Commit the visual system**

```bash
git add frontend/src/styles/global.css
git commit -m "feat: add clean responsive confession styling"
```

### Task 5: Gate and Deploy the Site with GitHub Pages

**Files:**
- Create: `frontend/tests/vite-config.test.ts`
- Create: `.github/workflows/deploy-pages.yml`

**Interfaces:**
- Consumes: `frontend/vite.config.ts`, the frontend npm scripts, and the moved Skill test path.
- Produces: a CI pipeline that deploys `frontend/dist` only after all repository checks pass.

- [ ] **Step 1: Write the failing base-path test**

Create `frontend/tests/vite-config.test.ts`:

```ts
import { describe, expect, it } from 'vitest'
import config from '../vite.config'

describe('Vite configuration', () => {
  it('uses the LoveRiver GitHub Pages base path', () => {
    expect(typeof config).toBe('object')
    expect((config as { base?: string }).base).toBe('/LoveRiver/')
  })
})
```

Temporarily change `base` in `frontend/vite.config.ts` to `'/'`, run `npm test -- tests/vite-config.test.ts`, and confirm it fails with an expected/received base-path mismatch. Restore `base: '/LoveRiver/'` immediately afterward.

- [ ] **Step 2: Run the restored base-path test**

Run:

```bash
cd frontend
npm test -- tests/vite-config.test.ts
```

Expected: one test passes.

- [ ] **Step 3: Create the Pages workflow**

Create `.github/workflows/deploy-pages.yml`:

```yaml
name: Deploy LoveRiver Pages

on:
  push:
    branches: [main]
    paths:
      - frontend/**
      - skills/dating-action-coach/**
      - .github/workflows/deploy-pages.yml
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Test dating action coach Skill
        run: python skills/dating-action-coach/scripts/test_dating_store.py

      - name: Set up Node
        uses: actions/setup-node@v4
        with:
          node-version: 22
          cache: npm
          cache-dependency-path: frontend/package-lock.json

      - name: Install frontend dependencies
        working-directory: frontend
        run: npm ci

      - name: Type-check frontend
        working-directory: frontend
        run: npm run typecheck

      - name: Test frontend
        working-directory: frontend
        run: npm test

      - name: Build frontend
        working-directory: frontend
        run: npm run build

      - name: Configure Pages
        uses: actions/configure-pages@v5

      - name: Upload Pages artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: frontend/dist

  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    needs: build
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
```

- [ ] **Step 4: Reproduce the workflow checks locally**

Run:

```bash
/usr/bin/python3 skills/dating-action-coach/scripts/test_dating_store.py
cd frontend
npm ci
npm run typecheck
npm test
npm run build
test -f dist/index.html
```

Expected: 19 Skill tests pass, all frontend tests pass, the build succeeds, and `dist/index.html` exists.

- [ ] **Step 5: Commit Pages deployment**

```bash
git add .github/workflows/deploy-pages.yml frontend/tests/vite-config.test.ts
git commit -m "ci: deploy verified frontend to GitHub Pages"
```

### Task 6: Document Customization and Run Final Acceptance

**Files:**
- Create: `README.md`
- Create: `frontend/README.md`
- Verify: all files from Tasks 1–5

**Interfaces:**
- Consumes: the final repository layout, npm scripts, content file, and Pages workflow.
- Produces: clear operator documentation and an evidence-backed release candidate.

- [ ] **Step 1: Write the root repository guide**

Create `README.md`:

```markdown
# LoveRiver

LoveRiver 包含两个相互独立的部分：

- `skills/dating-action-coach/`：面向 Codex 的中文脱单行动教练 Skill。
- `frontend/`：干净、无照片、纯阅读的首次表白网站模板。

## 使用 Skill

将 `skills/dating-action-coach` 安装到 Codex Skills 目录后，在对话中调用 `$dating-action-coach`。Skill 的本地记录由其脚本管理；请勿把个人关系数据提交到本仓库。

验证 Skill：

```bash
python3 skills/dating-action-coach/scripts/test_dating_store.py
```

## 定制表白网站

只需编辑 `frontend/src/content/confession.ts`，修改称呼、开场、三段表达、邀请、回应提示和署名。不要在页面组件中硬编码个人内容，也不要提交不希望公开的信息。

本地预览：

```bash
cd frontend
npm install
npm run dev
```

验证生产版本：

```bash
npm run typecheck
npm test
npm run build
```

## 部署

仓库通过 `.github/workflows/deploy-pages.yml` 部署 `frontend/dist`。在 GitHub 仓库设置中把 Pages source 设为 **GitHub Actions**；推送到 `main` 且相关检查通过后，站点发布到：

`https://yingyuankai.github.io/LoveRiver/`

网站不包含后台、回应收集、统计分析或浏览器存储。
```

- [ ] **Step 2: Write the frontend operator guide**

Create `frontend/README.md`:

```markdown
# LoveRiver Confession Frontend

这是一个 Vite + React + TypeScript 静态站点。页面没有后台、表单、回应按钮、统计分析或照片模块。

## 命令

```bash
npm install       # 安装并锁定依赖
npm run dev       # 本地开发
npm run typecheck # TypeScript 检查
npm test          # Vitest 测试
npm run build     # 生成 dist/
npm run preview   # 预览生产构建
```

## 修改文案

编辑 `src/content/confession.ts` 中导出的 `confession`。保持三段 `reasons`，不要留空字段。提交前运行 `npm run typecheck && npm test && npm run build`。

网站部署在项目路径 `/LoveRiver/`。如果仓库名称发生变化，需要同步更新 `vite.config.ts` 的 `base` 和对应测试。
```

- [ ] **Step 3: Run the complete automated verification suite**

Run from the repository root:

```bash
/usr/bin/python3 skills/dating-action-coach/scripts/test_dating_store.py
/usr/bin/python3 /Users/bard/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/dating-action-coach
cd frontend
npm ci
npm run typecheck
npm test
npm run build
```

Expected: 19 Skill tests pass, the Skill validator reports success, all frontend tests pass, and Vite builds `dist` without errors.

- [ ] **Step 4: Check privacy and scope invariants**

Run from the repository root:

```bash
! rg -n --glob '*.ts' --glob '*.tsx' "fetch\\(|XMLHttpRequest|localStorage|sessionStorage|document\\.cookie" frontend/src
! rg -n --glob '*.tsx' --glob '*.html' "<form|type=['\"]submit|<img" frontend/src frontend/index.html
```

Expected: both commands exit 0 with no output, confirming there are no networking/storage calls, forms, submit controls, or images in source.

- [ ] **Step 5: Repeat final visual acceptance on the production build**

Run `npm run preview -- --host 127.0.0.1` in `frontend/`, open the printed `/LoveRiver/` URL, and verify desktop and mobile views against the design spec. Confirm the page is clean, photo-free, read-only, keyboard accessible, and free of horizontal overflow.

- [ ] **Step 6: Commit documentation**

```bash
git add README.md frontend/README.md
git commit -m "docs: explain Skill and confession site usage"
```

- [ ] **Step 7: Inspect the final history and worktree**

Run:

```bash
git status --short
git log --oneline -7
```

Expected: the worktree is clean and the history contains separate commits for organization, typed content, semantic page, styling, Pages deployment, and documentation.

# Interactive Course Standard (Conan Learning Portal)

Every interactive HTML course under [`courses/`](../courses/) follows one shared
design system. **The canonical, versioned spec lives in the
`interactive-course-builder` skill**, not here — this file is the in-repo pointer
+ registry so the repo is self-describing.

## Where the standard lives

```
~/.claude/skills/interactive-course-builder/
├── SKILL.md        loader — when/how to use, non-negotiables
├── reference.md    full spec — tokens, components, pedagogy, a11y, LMS contract, ship checklist
└── template.html   the executable standard — copy this to start a new course
```

Invoke with `/interactive-course-builder`, or it auto-triggers on course work.

**Philosophy:** *unify the system, theme the surface.* One structure, one
component kit, one engine, one accessibility bar — a per-course `data-theme`
accent is the only thing that changes, so each course **stands alone** yet
belongs to the family.

## What "to the standard" means (quick gate)

- Started from `template.html`; **no external JS libs**; one self-contained file.
- Color only via semantic tokens; light mode by default, dark mode through the persisted topbar toggle.
- Nav/progress/pagination derive from the single `LESSONS` array.
- Group lessons by level (L1–L5). Show difficulty and prerequisites as plain
  text where they help learners choose a starting point. Each lesson has
  objectives, a takeaway, a quiz and at least
  one diagram, comparison or table.
- WCAG 2.2 AA (skip-link, focus rings, keyboard, 44px targets, reduced-motion).
- Emits `postMessage({type:'lms:progress', percent, …})` — see LMS contract below.

## LMS integration contract (verified against the app)

The portal renders each course in a signed-in iframe
(`app/src/app/(app)/(learner)/courses/[slug]/CourseContent.tsx`). It:
- **Consumes** `window.postMessage({type:'lms:progress', percent})` from the
  course to record progress (takes the max; caps at 99 until "mark complete").
- Falls back to **iframe scroll position** when a course sends no message.
- Exposes a `window.storage` bridge the engine prefers over `localStorage`.

Keep the `lms:progress` message shape stable. `lms:lesson-change` is emitted by
the engine but not yet consumed (forward-compatible).

## Course registry

The public catalog is [`courses/index.html`](../courses/index.html). There are
**14 base courses and five English mirrors**. Counts below include recap lessons
and come from each course's `LESSONS` array. Choose a branch for the task at hand;
completing every course is not a prerequisite for building an agent.

| Course | Lessons | Suggested preparation | Practice outcome |
|---|---:|---|---|
| [Practical AI](../courses/ai-practical-playbook.html) · [EN](../courses/ai-practical-playbook.en.html) | 19 | None | A brief, checked sources and a reconciled calculation |
| [AI Work Agents](../courses/ai-work-agents-practical-guide.html) | 14 | Practical AI | A delegated office task with a permission boundary and result receipt |
| [Agent Operations](../courses/ai-agent-operational-training.html) · [EN](../courses/ai-agent-operational-training.en.html) | 23 | Work Agents | A staging workflow with accepted/rejected rows and recovery |
| [Context & Harness](../courses/context-harness-engineering.html) · [EN](../courses/context-harness-engineering.en.html) | 18 | Programming basics | A runtime with scoped context, tools, Agent SDK hooks and protected side effects |
| [Reliability & Evaluation](../courses/agent-reliability-evaluation.html) | 20 | A task to evaluate | A held-out eval set, failure cases, multi-turn/red-team checks and a rollout gate |
| [AI Application Lab](../courses/ai-application-engineering.html) | 13 | Python, JSON, Git and basic SQL | An offline workflow, a completed policy checkpoint, MCP/outbox bridge and independently checked crash/replay behavior |
| [Loop Engineering](../courses/loop-engineering.html) | 13 | Context & Harness; Reliability foundations | A bounded loop with an independent verifier, worktree/merge queue and resume state |
| [MCP & Tool Layer](../courses/mcp-tool-layer.html) | 19 | Context & Harness | A versioned tool contract with authorization, Skills/MCP/A2A selection and failure checks |
| [Agentic Software Development](../courses/agentic-software-development.html) · [EN](../courses/agentic-software-development.en.html) | 28 | Context & Harness; software development | A repo playbook with context/model routing, supply-chain checks, handoffs, recovery and a reviewable code change |
| [RAG](../courses/rag-information-retrieval-course.html) · [EN](../courses/rag-information-retrieval-course.en.html) | 23 | Retrieval basics; Reliability foundations | A query/qrels baseline, ablation, index ops plan and tenant/ACL negative test |
| [Fine-tuning](../courses/llm-finetuning.html) | 18 | Prompt/context baseline; Python | Leakage-safe data splits, RFT/adapter ops plan and a paired comparison with the baseline |
| [DSS & Data Warehouse](../courses/dss-datawarehouse-idss-course.html) | 21 | Data and programming basics | A decision/data design with explicit uncertainty and evidence limits |
| [Agentic Decision Systems](../courses/decision-intelligence-agentic-systems.html) | 23 | DSS; Reliability statistics sections | A decision contract, estimand, evidence record and abstention path |
| [Typed Decisions / Jev](../courses/typed-decision-systems-jev.html) | 18 | Decision Systems; API programming | A typed selector with policy checks, calibration, shadow eval and recovery |

Keep repeated foundations short so each HTML file works independently. Operations
owns user-side execution; Context owns runtime and memory lifecycle; Reliability
owns measurement; Loop owns repeated execution; Decision Systems owns intervention
and action policy. Fine-tuning is optional for agent development, and DSS is not a
prerequisite for ordinary RAG.

### Course structure

Context and Harness stays in one course because its software-development and
team workflows connect context choices with runtime controls. Splitting those
chapters would duplicate the cross-layer examples.

### Standalone behavior

Preserve lesson IDs and the LMS message contract when editing a course. Dense
diagrams use local horizontal scrolling, with captions at page width.

Practical AI and its English mirror inherit the portal theme when embedded and
the operating-system preference when standalone; they have no local theme
toggle. The other course files provide an in-course theme control.

### Editorial rules

Teach the concept directly. Keep worked examples, sources and the assumptions
needed to interpret them. Product releases, research years and regulatory dates
belong with the facts they qualify.

Keep review dates, knowledge-cutoff badges, checker names and approval claims
out of learner-facing copy. Record verification in the pull request instead.
Use concrete titles and descriptions; remove repeated introductions, empty
superlatives and slogans that restate the heading.

Use the complete lesson name in the contents and sidebar. Give each title the
width to wrap at word boundaries. Keep a technical identifier intact in source
and allow a visual break at punctuation or, if necessary, within a long token.
Write a summary as a short paragraph. Keep the quiz question and answer state
visually distinct from that summary.

Review the published HTML with a lesson, a long answer and the phone menu
open in turn. Inspect individual table cells and the bounds of the text inside
each reading column. A dense table may scroll inside a labelled, keyboard-
accessible region. Test one arrow-key scroll inside it and check that the
current lesson stays selected. The saved drafts under `course-sources/` can
predate the published lessons. Assemble a draft into a preview and compare its
lesson list, navigation and layouts before replacing a published file.

## Related skills

- `anti-slop-review` — fact-check & de-slop course prose before shipping.
- `a11y-audit` — deep WCAG pass on the rendered course.
- `codebase-to-course` — a *different* tool: turns a codebase into an explainer;
  not the house training-course system.

## Diagram regression gate

`node scripts/audit-svg-clip.mjs` measures SVG text and shape bounds, clipping
ancestors, desktop canvas width and rendered font size at 375/768/1440/1920/2560px.
Run `node scripts/audit-svg-clip.mjs --self-test` to exercise the detector against
clipped shapes/wrappers, accessible scroll regions and transformed geometry. The local regression floor is 8 CSS px; this is
not a WCAG font-size certification. Dense diagrams can retain their native scale
inside a labelled, focusable horizontal scroll region; captions stay at page
width. The shared course canvas is 1280px. Lesson paragraphs, objectives and lists use
the available column up to the same right edge as figures and tables. On narrow
screens, text wraps naturally inside the page gutters. Dense
figures show a scroll cue only when needed. Manual inspection still checks
meaning, contrast, labels and arrows.
The audit runs in `scripts/verify.sh` and the versioned pre-push hook. Enable the
hook on a fresh clone with `git config core.hooksPath .githooks`; it needs the
app's Playwright dependency and an installed Chromium or macOS Google Chrome.

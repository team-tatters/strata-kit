# Principles — the questions a screen is judged by

design.system reads this file at the judge step. These are questions, not formulas: they weigh priorities against
each other, and a finding names the one a screen breaks. They sit under the product's values (the project's
`design/system.md`) and above its moves; a question never overrides a value the person wrote, and a number never
appears here.

Read top-down to learn the system. Read bottom-up to fix a screen: the feeling, then the question it breaks, then
the move that restores it.

## Design principles (Apple HIG, reintroduced 2026-06)

| Principle | What it asks for | Question for an app or tool screen |
|---|---|---|
| Purpose | Focus on what matters most; the design serves what the product is for | Is this screen's first job (instruct, supervise, review, approve) visible at a glance? Does anything secondary cover it? |
| Agency | People do it their way; no trapping flows or modes; mistakes are easy to recover from | Can the person stop, undo or change what an agent is doing at any time? Is the way back visible? Can a guided flow be skipped? |
| Responsibility | Act in the person's interest; say what is done and why; ask for no more than needed | Can the person trace what the agent did, why, and with which permission? Are writes, commands and sends outside the machine marked as such? Is any secret shown on screen? |
| Familiarity | Build on what people know; consistent look and behaviour; clear feedback | Do trees, tabs, diff colours and shortcuts follow the platform and the tools people already use? Does the same element look and act the same on every screen? Is a change of state answered at once? |
| Flexibility | Adapt to context; accessibility first; keep context; many inputs | Can every job be done from the keyboard alone? Is each thing where one expects it at any window size, split or display? Do themes, larger text and increased contrast hold? |
| Simplicity | Clear and direct — not minimalism; only what is needed; short words; a hierarchy | Density kept, is there noise (standing borders, fills, badges)? Are labels short and exact? Are the current place and the next step visible? |
| Craft | Every detail is a decision; tested where it is used; kept up after release | Do alignment and spacing sit on the product's steps? Are the empty, error and loading states finished? Does it hold up after hours of running? |
| Delight | Decide the feeling; do not confuse decoration with it | Does motion do a job — show a direction, confirm a result? Does any animation get in the way of the work? |

Agency and Responsibility are the two that general web design skills hardly touch and that an agent tool is judged
by first.

## System principles (the Liquid Glass design system, WWDC25)

| Principle | Core | Applied to a tool |
|---|---|---|
| Hierarchy | Controls and navigation are a functional layer above the content and give it the focus | Chrome (toolbar, sidebar, tabs) is the functional layer; code, diffs, logs and conversations are the content. Is the content always the lead? |
| Harmony | Shapes follow concentric curvature, size and proportion | Does the corner radius shrink with each nested container? Does the interface play in the same key as the system? |
| Consistency | Platform conventions hold as the window and display change | Do the layout rules hold through resize, full screen and split? |

Take the method, not the material. A web-view app (Tauri, Electron) does not imitate the glass; it takes the
layering, the concentric radii, and grouping instead of decoration. A translucent material over code, a diff or a
terminal is a finding, not a style. Remove backgrounds and borders that carry no meaning; hierarchy comes from
layout and grouping.

## Agent tools — what an agentic development environment adds

| Principle | Question | Leans on |
|---|---|---|
| Agent state at a glance | Are running, waiting, needs approval, failed, done and cancelled told apart by icon, colour and words together — never by colour alone? | Familiarity, Flexibility |
| An approval request is never buried | Does a request for permission or a risky action stay out from behind scroll, a fold or another tab? Is it shown app-wide (badge, notification)? | Responsibility, Agency |
| Stop and go back at any time | Are stop and restore always in the same place, with a shortcut? | Agency |
| A change is proven by its diff | Can the result be checked against a diff, a file list and a command log — not only a summary? | Responsibility |
| Parallel work reads overview first | Are several agents or worktrees seen together on one screen, and one of them entered from there? | Simplicity, Hierarchy |
| Quiet through a long session | Do streaming output, toasts and spinners keep pulling the eye? Is the person told when it finishes, and only then? | Simplicity, Delight |
| The source stays attached | Can each result be traced to the model, tool, file or command it came from? | Responsibility |
| Keyboard first | Can instruct, approve, refuse, stop and move through a diff all be done from the keyboard, with the focus visible? | Flexibility |

## How a design language is laid out (after VS Code's design-philosophy)

- Values: the feelings the interface must give, three or four, each with the thing it pulls against (calm against
  density). They are the product's and live in the project's note.
- Principles: the questions above — independent of any pixel value.
- Moves: tokens, radius tiers, a spacing ramp, a type ramp of few weights, icon sizes, stroke, colour by theme,
  reveal on intent, capitalisation — each with the rule for choosing a value. They are the product's.

Moves that recur in dense interfaces, as starting points the product's note may replace:

- A panel with a standing fill and border shows its chrome on hover and focus only.
- A settings row whose label, help and action weigh the same lowers the help and quiets the action.
- Two floating dialogs with different radii take the same overlay tier.
- Quiet at rest, present on intent: nothing shouts while nothing is happening.
- Motion shows a direction or confirms a result, and honours reduced motion.

## When principles conflict

Name the one that gave way and write it in the project's note as an exception with its reason. An exception the
note already holds is not reported again.

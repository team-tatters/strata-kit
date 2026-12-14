# Platform checks

design.system reads the section for the platform a screen runs on. A check is a platform convention, so breaking
one misleads people who know the platform; the product's note may record an exception with its reason.

## macOS (HIG — Designing for macOS)

| What the platform is like | Check |
|---|---|
| Large, high-resolution and multiple displays | On a wide window, are there fewer nesting levels and modals, and more content — at a density the eye can hold for hours? |
| Keyboard and pointer | Does every command have a shortcut? Is a keyboard-only path through each job possible? |
| Minutes to hours of focused work, beside other apps | Is the change between an active and an inactive window natural? Is anything distracting over a long session? |
| The menu bar | Is every command reachable from the menu bar? Toolbars and context menus are additions, not the only way. |
| Windows resize, hide, move, go full screen | Does the smallest size hold? Is the window's state restored? |
| High-precision input | Are selecting a diff line and dragging a divider exact to the pixel? |
| Touch on a Mac (HIG, 2026-10) | Controls may grow on touch, but the default size and density stay those of keyboard and pointer. |
| Personalisation | Can the person arrange the toolbar and the views they use, and choose colour and type? |

Controls: mini, small and medium controls are rounded rectangles; large and extra large are capsules. A dense tool
lives in mini to medium. System colours change across light, dark and increased contrast, so increased contrast is
a state to look at, not an afterthought.

Mistakes that come from phone habits: a hamburger where a sidebar belongs, a full-window modal for a small choice,
commands only behind a gesture or a hover, a bottom tab bar.

## Windows (Fluent 2 · Windows app design)

- The title bar, the system menu and the caption buttons follow the platform; a custom title bar keeps drag,
  double-click to maximise and snap layouts.
- Shortcuts follow Windows conventions (Ctrl, Alt with access keys, F6 between panes); menus show them.
- High contrast themes use system colours; nothing is hard-coded over them.
- Text scaling to 225% and display scaling keep the layout whole.

## iOS and iPadOS — when the same product also ships to a phone or tablet

- Touch targets at least 44pt; the main action within thumb reach; safe areas respected.
- One purpose per screen; the platform's navigation and transitions; a drawer or sheet instead of a squeezed
  desktop layout.
- Type follows Dynamic Type; an external keyboard still works where one is attached.
- What only hover reveals on the desktop is always visible here.

## Developer tools in general (VS Code UX guidelines · IntelliJ Platform UI guidelines · Evil Martians)

- Containers keep their roles: navigation at the side, the work in the middle, output and terminals below or
  beside; a new view goes into an existing container before a new one is made.
- Something that looks different from the rest of the tool reads as foreign and lower in quality.
- Speed, discoverability with progressive disclosure, predictability, room for several tasks at once, resilience,
  and visible governance of what the AI may do.
- Capitalisation, validation messages and mnemonics follow one rule across the product.

## How each stack is looked at

| Stack | How to capture | Note |
|---|---|---|
| Tauri | The web layer in a browser against a fixture backend (Playwright), in the engine the app's web view uses; `tauri-driver` with WebDriver where the platform supports it | The native window, title bar and menu bar are not in a browser capture — look at the running app for those |
| Electron | Playwright `_electron.launch()`, `firstWindow()`, `screenshot()` | Playwright's Electron support is experimental |
| Native (SwiftUI, AppKit, WinUI, Qt) | A screenshot of the running app and its accessibility tree (Accessibility Inspector, UI Automation); XCUITest or Appium to automate | |
| Any | Screenshots or design frames the person provides | When nothing can be captured |

States are set through a fixture, not by running a real agent: a state reached by chance cannot be captured twice.

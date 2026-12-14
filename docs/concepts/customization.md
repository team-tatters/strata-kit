---
title: Customization and configuration management
status: ready   # draft | ready — only ready pages are published
translated_from: 4f9e49263dc6
---

# Customization and configuration management

> For anyone who wants to fit the kit's rules to their own project, team and habits. After reading, you can tell what can be changed and where, why a change carries over unchanged to the next session and the next person, and which changes need no edit to the kit and which have to be added to it.

## Summary

strata-kit is not a tool that asks you to use fixed rules as they are. Profiles, cards, layer maps, check grades and skills are all **configuration** kept in files, and people can pick, switch off and add to that configuration to suit their situation. Every change is written to a file along with its reason, so the agent in the next session and anyone who joins later start from the same configuration. This page calls that **configuration management**. Being able to customize, and having that customization last, is at the centre of the methodology.

There are three places to make changes. Most changes end in the **project**: choosing a profile, switching off should cards with a reason, reclassifying an existing folder structure with a layer map, setting check grades, and pulling the project's own constraints out of its decisions. Your own habits that span several projects go in the **user layer** as your own skills. Things that mean something to everyone, such as a new language profile or a new card, are added to the **kit**.

## Why it is needed

Agent guidance usually starts as a single prompt file. That is convenient at first, but as the project grows, three things go wrong. Nobody can see who added a rule or why, so nobody can judge whether it is safe to remove; the same rule is copied into each project in slightly different wording; and when a rule changes, guidance already written does not pick up the change. The result is a cycle: fixing a rule breaks something elsewhere, and fixing that undoes an earlier decision.

strata-kit treats rules as data rather than prose. A card has a strength, conditions for when it applies, and counter-examples; a profile lists which cards it turns on by default; and a project records in its manifest which of them it accepted and which it switched off, with the reason. The wizard rebuilds the guidance files from this data. So when a rule changes, you rebuild the guidance, and what the project chose stays as it was. Because changes flow in one direction only, one fix undoing another becomes much rarer.

This structure is also meant to lead to the same shape whatever the user's background. A Kotlin developer and a SwiftUI developer use different words, but both work inside the same frame: "layers are set by role, tools guard the direction, and exceptions are kept with their reasons". Even across languages and teams, complexity piles up in the same places, so judgement learned in one project carries straight over to another.

## How it works

### What you change in the project

Changes made in the project stay in that project's Tier P ([Where records live](where-records-live.md)) and are reviewed together with the code.

| What | How | Where it is kept |
|---|---|---|
| Profile | Pick from what the wizard proposes after reading the repository, or set it with `--profile` | `kit_profile` in `profile.yaml` |
| Switching off a should card | `--waive <card>=<reason>` | In the manifest, with the reason. The session header shows waived cards and their reasons |
| Opt-in must cards | `--adopt <card>` or `--decline <card>=<reason>` | Manifest |
| Check grades | `--enforce <family>=<advisory\|default\|block>` | `enforcement` in the manifest |
| Reclassifying existing folders into layers | Write down which path maps to which layer. No files are moved | `layer-map.yaml` |
| Violations that already exist | Freeze them as a baseline and block only new ones | Baseline file |
| The project's own rules | Pull the constraints that can be checked out of decision records | `constraint-registry.yaml`. A summary goes into the guidance |

Asking for a reason when you switch a card off is not meant to slow you down. Without a reason, nobody can later judge whether it is safe to switch the card back on. must cards cannot be switched off; changing a must takes a decision that changes the card itself ([Cards and base rules](cards-and-constitution.md)).

### What you change in the user layer

Your own habits that span several projects go in `~/.strata/skills`. `local/` holds skills you write yourself, and `packs/` holds optional packs the kit provides (ideation, design). The user layer only **adds** skills. A skill with the same name as a core skill is refused; only when you want to replace a core skill do you say so explicitly with `overrides: <skill>`. The session header then always shows that replacement, so you never end up working under different rules without knowing it.

### What you add to the kit

Profiles for a new language or stack, and new cards that mean something to every project, are added to the kit. A profile is one folder, `profiles/<family>.<name>/`, and its `profile.yaml` lists the detection rules that recognise a repository, the layer description, the check tools and the cards it turns on by default. How the language expresses things goes in the profile documents, and checker templates go in `enforcement/`. A new profile starts as `draft` and becomes `active` once its checker has been run on a real project and left a record. There is currently no place for profiles in the user layer, so you add a profile of your own by forking the kit or contributing to it.

### How changes carry over

Every change is a file, and the guidance is built from those files. That guarantees three things.

- **The next session starts from the same configuration.** Every session header shows the profile, the must cards in force, and the waived cards with their reasons.
- **Upgrading the kit keeps the project's choices.** When the core changes, the wizard rebuilds the guidance, but what the project picked and switched off is in the manifest, so it still applies.
- **You can trace why something was decided.** A waiver has its reason, a constraint has the decision it came from, and a decision has its alternatives and grounds.

## Example

Here is a real case of fitting one SwiftUI app to the kit, with only the names changed.

Before adopting the kit, this app already used folders such as `Data/`, `Health/` and `Shared/`. Instead of moving folders to match the kit's layers, the team reclassified them by role in the layer map, with entries like "files on this path are state owners, so DataState; this path is pieces of screens, so Feature Block". Not a single file was moved.

Layer violations that already existed when the checker first ran were frozen in a baseline file, so only new violations were blocked. The app's own rule, that views must not use colour values that bypass the design tokens, was first recorded as a decision, then moved into the layer map's style rules and the project constraints so that the checker enforces it. The judgement "use one kind of observable model throughout, and bring in the new kind only together with a decision to raise the target OS" was also kept as a constraint, so the agent in the next session does not ask the same question again.

All of these changes live in that app repository's `.strata/` and went in through code review. The kit's SwiftUI profile itself did not change.

## Common misunderstandings

**"If I customize, I have to redo it every time the kit is updated."** The project's choices live in the project's manifest, not in the kit. Upgrading the kit only rebuilds the guidance; the choices still apply.

**"Switching off a should card breaks the rules."** should is the strength designed to be switched off when there is a reason. Switching it off with the reason written down is using it as intended.

**"To follow the layer structure, I have to reorganise my folders."** Layers are set by role. Reclassifying existing paths with a layer map gets you the same checks without moving any files.

**"Making my own profile requires agreement from other people."** You can add a profile to your fork of the kit and use it on your own. If it turns out to be useful to others, contribute it then.

## Related pages

- [Cards and base rules](cards-and-constitution.md) — the difference between must and should, and how to change a card
- [Layers and names](layers-and-naming.md) — why layers are set by role
- [Checks and grades](grades-and-checks.md) — advisory, default and block
- [Where records live](where-records-live.md) — where your changes are kept
- [Bring it into a project](../guides/set-up-a-project.md) — the steps for choosing a profile and cards with the wizard

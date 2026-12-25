# Russian Doll: Read Me First

Russian Doll is proprietary development infrastructure for navigating, maintaining, and recovering large projects. It is **not** a customer-facing feature, a product runtime dependency, or something that ships inside the product being built.

Its job is simple: make a project understandable and safely changeable by a human or an AI that arrives with little or no retained context.

Conversation Foundry uses this V4 system as private development infrastructure. It intentionally contains multiple nested areas so that the navigation contract can be exercised rather than merely described.

## The problem it solves

Large projects lose context faster than they lose files. A new contributor may see thousands of paths but not know:

- what the project is trying to achieve;
- which folder is authoritative for a particular concern;
- what is active, incomplete, generated, historical, or intentionally deferred;
- which assumptions were made before they arrived; or
- whether a change in one small area has made the project-level story stale.

This is especially acute for a stateless AI. Each session may begin without the reasoning, decisions, and route taken in the previous one. Asking it to "inspect the repository" is not a reliable recovery procedure. A human under time pressure has the same problem in a milder form.

Russian Doll turns the directory tree into a structured, top-down recovery path. Every managed folder tells a newcomer where they are, why the folder exists, what to read next, what remains unfinished, and how that local work relates to its parents and the project root.

## The central idea

The project is documented in nested scopes, like a Russian doll:

~~~text
project root
  └── program or domain
        └── component
              └── implementation or test area
~~~

Each scope has a small, predictable navigation surface. Start broad, establish intent, then move down only into the branch relevant to the task. When work is complete, update the local truth and propagate its effect back up the ancestor chain. The root remains a current project map instead of a stale overview written once at the beginning.

The system does not ask someone to memorize the tree. It supplies the route at each layer.

## What to read first when you have no context

Use this sequence before making a substantive change:

1. Read this guide to understand the protocol and its boundaries.
2. Read root [START_HERE.md](START_HERE.md). It is the command center: project purpose, required root documents, recovery order, current generated tree, and propagation state.
3. Read [DOCUMENTATION_DISCIPLINE.md](DOCUMENTATION_DISCIPLINE.md). Documentation is part of pass completion, not optional cleanup.
4. Read root [BREADCRUMB.md](BREADCRUMB.md), [TODO_FINISH_ME.md](TODO_FINISH_ME.md), and [HANDOFF.md](HANDOFF.md). Together they identify the recovery route, known incompleteness, and the last verified state / next action.
5. Read the focused root document for the task: for example REQUIREMENTS.md, IMPLEMENTATION_PLAN.md, QA_TEST_PLAN.md, RELEASE_GATE.md, or EVIDENCE_LOG.md.
6. Use the root tree in START_HERE.md or [FILE_TREE.md](FILE_TREE.md) to choose one relevant child folder. Do not scan unrelated branches by default.
7. In that child, repeat the local sequence: START_HERE.md, BREADCRUMB.md, TODO_FINISH_ME.md, then the local task documents. Continue downward only as needed.
8. Before editing, run the read-only health checks in the next section. State the task, the scope selected, and any uncertainty you found.

For a stateless AI, this sequence is its substitute for remembered project history. For a human, it is a fast, repeatable onboarding path that avoids guesswork.

## What the documents mean

The documents have distinct jobs. They are not intended to be duplicate prose.

| Document | Question it answers |
| --- | --- |
| START_HERE.md | Where am I, what is this scope for, and what is the immediate route? |
| BREADCRUMB.md | How did I get here and where do I go to recover upward? |
| TODO_FINISH_ME.md | What remains incomplete or requires a decision? |
| README.md | What is this scope for and how should a newcomer use it? |
| WORKFLOW.md | What sequence is expected for work in this scope? |
| REQUIREMENTS.md / IMPLEMENTATION_PLAN.md | What must be true and how is the work intended to proceed? |
| QA_TEST_PLAN.md / EVIDENCE_LOG.md | How is the work checked and what was actually observed? |
| HANDOFF.md / CHANGELOG.md | What changed, what is the current state, and what should happen next? |
| FILE_TREE.md / FILE_TREE.txt | What files and nested folders currently exist? |
| PROPAGATION_MANIFEST.md | What project state was included in the current propagation digest? |

Folder classes keep this proportional. Class A (root) carries the complete governance and handoff stack; Class B carries the operational stack for a major area; Class C uses a compact local-navigation stack. The exact required documents are defined by the engine, not left to memory.

## Why this is not excessive documentation

Russian Doll is not a request to write a separate essay about every file. It is a controlled memory system with four practical properties:

- **One question per document.** Documents have named roles, so the same status or rationale should not be recopied everywhere.
- **Progressive disclosure.** A newcomer reads a small root set, then only the relevant branch. The full repository never has to be loaded into working memory.
- **Machine-checked maps.** Trees, manifests, and propagation digests are generated and verified rather than manually trusted.
- **Explicit incompleteness.** TODO_FINISH_ME.md and the required status markers prevent placeholders, assumptions, and unfinished work from silently presenting as complete.

The alternative in a massive project is usually not "less documentation." It is undocumented tribal knowledge, broad searches, stale summaries, repeated audits, and unsafe changes made without understanding their blast radius. Russian Doll moves that cost into a small, repeatable operating discipline.

It is only valuable when the content is truthful. The tooling can prove that the navigation contract is current; it cannot prove that a human-written requirement or claim is correct. Treat evidence, release decisions, and domain facts as separate things that still need honest review.

## How the engine enforces the map

[tools/russian_doll.py](tools/russian_doll.py) reads [russian_doll_config.json](russian_doll_config.json), which is the declared map of managed folders, their classes, titles, purposes, policy, published root label, and propagation exclusions.

The engine then:

1. Discovers folders and makes sure none are outside managed_folders.
2. Ensures each managed folder has the documentation required by its class.
3. Generates scoped directory trees and root file-tree snapshots.
4. Computes subtree and project propagation digests for non-excluded content.
5. Writes the digest into each START_HERE.md and the root manifest.
6. Reconstructs generated artifacts during verify and requires exact equality, including the published root label and configured root-purpose contract.

In V4, published root identity is configuration, not an incidental extraction directory name. That matters when a project is copied, zipped, restored, or opened from a temporary audit location: the recovery map still names the project the user recognizes.

## Safe orientation and recovery

From the project root, first use commands that inspect rather than rewrite:

~~~bash
python3 tools/russian_doll.py doctor
python3 tools/russian_doll.py verify
python3 tools/documentation_audit.py
~~~

If both pass, the navigation system is structurally current. That does **not** mean the product is complete, safe to release, or correct; it means the Russian Doll navigation contract is intact.

When you intentionally add, move, or change project material, follow this discipline:

~~~bash
python3 tools/russian_doll.py sync       # discover new folders into the declared map
python3 tools/russian_doll.py scaffold   # create missing required navigation docs
python3 tools/russian_doll.py refresh    # regenerate trees, digests, and manifest
python3 tools/russian_doll.py verify     # require a green navigation contract
~~~

fullpass runs scaffold, refresh, and verify together. Use upgrade only when you deliberately intend to rewrite required documents to the current templates. Run the V4 regression test after changing the engine or navigation configuration:

~~~bash
python3 tools/test_navigation_integrity.py
~~~

The detailed command reference is in [CLI_VERSION.md](CLI_VERSION.md), and the short operational sequence is in [WORKFLOW.md](WORKFLOW.md).

## Rules for humans and AI agents

- Begin with START_HERE.md; do not treat a deep file opened by search as the whole project story.
- Work top-down to gain context and bottom-up to propagate the consequences of a local change.
- Read the nearest local documents before changing that folder, then check the ancestor chain for project-level constraints.
- Do not call a green verify a product, security, test, or release approval.
- Do not overwrite a document merely to make a check pass; preserve genuine intent and record substantive decisions in the appropriate handoff/evidence documents.
- After meaningful work, update the applicable local truth, ancestor summaries, evidence, and handoff before refreshing and verifying navigation.
- If the docs and code/evidence conflict, stop treating the docs as authoritative fact. Investigate, reconcile the discrepancy, and record what was learned.

## Documentation is part of the definition of done

The authoritative maintenance contract is [DOCUMENTATION_DISCIPLINE.md](DOCUMENTATION_DISCIPLINE.md). Every generated `START_HERE.md` carries a standing reminder. Planned Class-C scaffold may remain compact, but once behavior in a scope becomes real, its owning local/ancestor docs must stop describing it as merely planned. Run `python3 tools/documentation_audit.py` before pass handoff to catch current-pass drift, stale activated Class-B templates, missing documentation-duty markers, and broken local Markdown links.

## What Russian Doll is not

It is not a replacement for source control, issue tracking, product requirements, tests, code review, release gates, backups, or human judgment. It does not make untrusted code safe, prove a build runs on every machine, or decide what the product should be.

It is the reliable route into and through a project: a persistent external memory and a verified navigation layer that lets a new human or stateless AI recover the right context before acting.

## Start here

Open [START_HERE.md](START_HERE.md), run doctor and verify, then enter only the branch that matches the task. If anything is unclear, use the nearest TODO_FINISH_ME.md, HANDOFF.md, and ancestor START_HERE.md files to identify the missing decision before changing the project.


## Conversation Foundry boundary

Russian Doll is used here only for private development context recovery, navigation, and auditability. It must be excluded from every customer package.

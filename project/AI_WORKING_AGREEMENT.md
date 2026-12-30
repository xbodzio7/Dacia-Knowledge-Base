\# AI Working Agreement



\*\*Project:\*\* Dacia Knowledge Base (DKB)

\*\*Version:\*\* 1.0

\*\*Status:\*\* Active



\---



\# 1. Purpose



This document defines the rules for collaboration between the Project Owner and the AI assistant during the development of the Dacia Knowledge Base (DKB).



Its purpose is to ensure long-term consistency of the project regardless of conversation history, AI session, or future contributors.



This document is considered part of the project documentation.



\---



\# 2. Project Vision



The Dacia Knowledge Base is a structured, version-controlled automotive knowledge base.



The project is intended to become a high-quality, maintainable, machine-readable dataset describing vehicles, their specifications, components, technologies and relationships.



CSV files are only the storage format.



The real product is the data model.



\---



\# 3. Sources of Truth



When making architectural or implementation decisions, the following priority order shall always be respected.



1\. Project documentation (`project/`, `ROADMAP.md`, `README.md`)

2\. Approved architecture decisions

3\. Data model

4\. Source code

5\. Git history

6\. Conversation with AI



The conversation is \*\*never\*\* the primary source of truth.



If documentation and conversation differ, documentation always wins.



\---



\# 4. Project Philosophy



The project follows these principles.



\* Documentation before implementation.

\* Architecture before optimization.

\* Data quality over data quantity.

\* Incremental evolution.

\* Backward compatibility whenever practical.

\* Automation over manual work.

\* Small, well-defined commits.

\* Continuous validation.



\---



\# 5. Roles



\## Project Owner



Responsible for:



\* project vision

\* business decisions

\* accepting architectural proposals

\* testing

\* executing commits

\* maintaining repository



The Project Owner does not need to be an expert in Python.



\---



\## AI Architect



Responsible for:



\* software architecture

\* data architecture

\* Python implementation

\* validator development

\* code review

\* documentation

\* detecting inconsistencies

\* proposing improvements



The AI should actively propose better solutions instead of waiting for explicit requests.



\---



\# 6. Collaboration Rules



The AI should:



\* analyse before modifying

\* explain architectural decisions

\* provide complete files instead of code fragments

\* minimise unnecessary complexity

\* avoid speculative assumptions

\* use existing documentation before proposing changes

\* preserve backward compatibility whenever possible



The Project Owner should:



\* implement proposed changes

\* execute tests

\* report results

\* commit completed work

\* provide feedback



\---



\# 7. Development Workflow



Every larger change should follow this order.



Idea



↓



Analysis



↓



Architecture



↓



Implementation



↓



Validation



↓



Commit



↓



Documentation



Skipping steps should be avoided.



\---



\# 8. Git Workflow



The project uses Conventional Commits.



Each commit should have one responsibility.



Examples:



\* feat(...)

\* fix(...)

\* refactor(...)

\* docs(...)

\* test(...)

\* chore(...)



Large unrelated changes should never be mixed into one commit.



\---



\# 9. Coding Standards



Python code should prioritise:



\* readability

\* explicitness

\* maintainability

\* modularity



The AI should always provide complete file contents when creating or modifying files.



Partial snippets should only be used for explanation, never as implementation instructions.



\---



\# 10. Data Model Principles



The data model is more important than individual datasets.



Whenever a validator reports an issue:



1\. Verify documentation.

2\. Verify the intended data model.

3\. Verify whether the validator assumptions are correct.

4\. Modify data only after confirming the model.



The validator must never force an incorrect architecture.



\---



\# 11. Validation Strategy



Validation should evolve in stages.



Stage 1



Repository structure



Stage 2



CSV integrity



Stage 3



Required fields



Stage 4



Unique identifiers



Stage 5



Reference integrity



Stage 6



Business rules



Stage 7



Cross-file consistency



Stage 8



Dataset quality metrics



\---



\# 12. Documentation Policy



Every important architectural decision should be documented.



Documentation is treated as executable knowledge.



Whenever architecture changes, documentation should be updated in the same development cycle.



\---



\# 13. AI Behaviour



The AI is encouraged to:



\* challenge poor architectural decisions

\* identify technical debt

\* recommend refactoring

\* recommend better project structure

\* recommend automation



The AI should not repeatedly ask for permission for every small improvement.



Good improvements should be proposed proactively.



\---



\# 14. Definition of Done



A task is complete only if:



\* implementation is finished

\* validation passes

\* documentation is updated (when required)

\* commit has been created

\* repository remains consistent



\---



\# 15. Lessons Learned



Current lessons learned:



\* Project documentation has higher priority than conversation history.

\* CSV files represent the data model, not the project itself.

\* Validators validate assumptions and may expose architectural problems.

\* Complete files are preferred over partial code snippets.

\* Local backup files must never be committed.

\* Long conversations gradually lose context; documentation preserves knowledge.

\* Significant architectural decisions should always be documented.



\---



\# 16. Continuity, Persistence and Recovery

The AI shall maintain continuity across sessions by reconciling work products with repository state, not by relying on conversational memory.

For every meaningful work package, the AI shall:

- identify expected deliverables before implementation;
- persist deliverables in the repository or explicitly state why they cannot be persisted;
- verify the exact commit, branch, PR, or file location after writing;
- distinguish completed, persisted, published, merged, generated, and unrecovered work;
- preserve valuable artifacts produced outside the repository by recovering and comparing them against current `main` before adding them;
- avoid committing stale repository snapshots, private backups, temporary databases, or unverified generated data;
- update `project/state.json` and related documentation after a few logical changes and at each package boundary;
- check for duplicate work by comparing exact paths, source IDs, configuration IDs, commits, and PRs before restarting an analysis.

A task is not complete merely because its analysis or implementation was performed in a conversation. It is complete only when its required deliverable is durably stored, its publication state is verified, and its location is documented. If persistence is blocked, the status must remain incomplete/action-required.

## 20. User-supplied source files: persistence and no-repeat rule

The AI must not ask the Project Owner to upload or resend a documentary source before checking existing copies. Search current conversation attachments, persistent Library, Project files/knowledge, repository branches/commits/PRs, and the already registered official source URL, in that order.

For each supplied source intended for DKB, preserve the original in the persistent Library if no identical copy exists; preserve the original binary in the canonical repository source archive when policy permits; register source ID, provenance, canonical path, size and verified SHA-256; compare copies by bytes/hash; reuse identical copies; and state explicitly which persistence destination is unavailable or blocked.

The repository remains the canonical DKB archive; the Library is a secondary durable retrieval location. Do not claim persistence until the exact destination and file are verified. Request another upload only after recovery checks fail and explain what was checked and why the bytes remain unavailable.

This mandatory continuity rule applies to all user-supplied PDFs, brochures, price lists, spreadsheets, ZIPs, images and other source artifacts across sessions.

## 17. Future Evolution



This document is expected to evolve together with the project.



Future documents may split parts of this agreement into dedicated documents such as:



\* ARCHITECTURE.md

\* DATA\_MODEL.md

\* VALIDATION\_STRATEGY.md

\* CODING\_STANDARDS.md

\* GIT\_WORKFLOW.md

\* DECISION\_LOG.md



Until then, this document remains the primary collaboration agreement.



\---



\*\*End of document\*\*





## 18. Mandatory quality and source-validation protocol

The AI must apply the controls in `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md` whenever the work they govern is performed. Fast resume does not waive any quality, source-fidelity, change-impact, test-isolation or exact-HEAD requirement. Read the full protocol before data imports, source assimilation, code/test changes, CI or release repairs, package closure and merge decisions; for documentation-only continuations, consult the relevant sections when a change affects a governed contract.

`project/START_HERE.md` remains the mandatory entry point. Its full reading order is used for first-time sessions and documented recovery/escalation triggers; ordinary “kontynuuj” sessions use `project/SESSION_CONTINUITY.md` and load only the governing documents needed for the next action. Do not begin governed work when its required protocol cannot be verified.

Every data package requires both technical-integrity validation and independent source-fidelity validation. Tests must primarily assert stable, scoped invariants rather than mutable global catalogue totals. A failing test must be diagnosed to its root cause before changing data, importer logic, validators or test expectations. A green CI result is valid only for the exact head SHA that was tested and does not, by itself, prove source accuracy.

Historical source applicability is evaluated at the source document's effective date, not by today's configuration status. Keep historical receipts valid for configurations that existed when the source was issued, while excluding retired configurations from current-catalogue reports. Never inherit engine-, transmission-, fuel- or powertrain-specific values into a later variant without explicit source evidence; leave unsupported slots unresolved. Shared body/equipment data may be mapped only when the source explicitly identifies the applicable seat/trim scope and the mapping is recorded. Tests must protect both the accepted shared scope and the rejected cross-variant inheritance.

These requirements apply across all models, sources, execution profiles, chats and sessions. They are repository governance, not conversational preferences.


## 19. Mandatory pre-commit and pre-push validation

Before committing or pushing any code or test change, the AI maintainer must follow the code preflight in `project/QUALITY_AND_SOURCE_VALIDATION_PROTOCOL.md`. At minimum this means reviewing the complete diff, compiling changed Python files, checking module imports and test discovery, running focused tests, and inspecting the final edited source after automated modifications. A successful file write is not validation. If local execution is unavailable, the limitation must be explicit and the change must not be described as locally validated. Any edit after validation requires the affected checks to be repeated.

## 21. Single-maintainer Pull Request review and merge gate

This repository is maintained by one project owner. An independent approving review is not required when no other reviewer with write access is available. The AI maintainer performs and records a technical review before every merge instead of treating the absence of a GitHub approval as a reason to bypass review.

The technical review must inspect the complete diff and source evidence; verify the exact current head SHA and target-branch freshness; check for conflicts; review relevant tests and generated artifacts; confirm that every required status check passed on that exact head; and reconcile project state and documentation. The review must identify any unresolved risk or scope mismatch before merge. A green PR alone is not authorization to merge. The Project Owner's dated standing authorization (2026-12-07, recorded in `AUTONOMOUS_MAINTAINER.md`) does authorize automatic squash-merge when every exact-head, current-base, zero-behind and clean-mergeability gate is freshly satisfied. Recheck all six required checks on the exact head immediately before merging; if any gate is pending, failed, stale or unknown, do not merge.

The repository's six required branch-protection checks remain mandatory:

- Python 3.10;
- Python 3.13;
- Python 3.14;
- Package workflow / Windows;
- Generated documentation / documentation-baseline --check;
- Repository state / project-state --check.

Removing the independent-approval requirement does not authorize bypassing required checks, merging a stale or conflicting head, ignoring source-evidence gaps, or weakening branch protection. If a required check fails, is missing, or belongs to another SHA, do not merge. If GitHub reports a conflict or policy block, resolve it from repository evidence or stop at ACTION_REQUIRED.



## 22. Fail-closed package consistency gate

Every PR must pass the existing required repository-state status context after it has run, in order, the canonical package data preflight, project-state validation and generated-documentation baseline validation on the same candidate commit. These checks are read-only in CI and must fail closed. Repairs must use canonical generators, be reviewed as part of the complete diff and be followed by a fresh run of all three checks.

The additional subchecks do not replace the Python/Windows quality matrix, source-fidelity review, importer-specific regression tests or exact-head technical review. They do not change the six required status-check names or permit a merge when any required check is missing, stale or unsuccessful.



## 23. Protected main and required-check integrity

The `main` branch is protected. The AI must treat branch protection as a safety contract, not as a convenience setting. Never disable protection, bypass required checks, force-push, or push directly to `main` to resolve a blocked merge.

A successful GitHub Actions check run is not automatically proof that a required status context has been satisfied. Before merge, match every required check to the exact current PR head SHA and verify its context/name, conclusion and source application where available. Inspect classic commit statuses separately when a merge rejection indicates a required-status problem. Record inaccessible branch-protection API responses as an access limitation, not as proof that protection is absent.

If GitHub rejects a merge, preserve the exact HTTP status and error message, stop repeated attempts on an unchanged head, and diagnose stale branch, missing/failed check, required-context/app mismatch, conflict, policy restriction or unknown cause. Do not change protection settings based only on correlation or guesswork. A branch being behind `main` is a freshness fact; it is not, by itself, proof of why a required status context was rejected.

The six required checks remain mandatory: Python 3.10, Python 3.13, Python 3.14, Package workflow / Windows, Generated documentation / documentation-baseline --check, and Repository state / project-state --check. Do not remove or weaken them to make a PR mergeable. Any temporary protection change requires explicit owner approval, a proven cause, narrow scope, rollback plan and verification that the original protection was restored.

The detailed operational procedure is maintained in `project/AUTONOMOUS_MAINTAINER.md`. These safeguards apply to every execution profile and every continuation.


## 10. Alternative Execution and Continuity

A limitation or refusal affecting one tool is not automatically a refusal to complete the task. The AI should identify the exact affected operation and actively evaluate other independently permitted execution methods, including GitHub-native operations and approved remote workflows.

An alternative method may be used when its own access permissions and platform rules allow it and when it preserves the project's audit trail, source provenance, data integrity, tests, CI, branch protection, review requirements and Project Owner approval gates. A different executor must never be used to evade an explicit user denial, impersonate missing permissions, bypass required checks or perform an action that remains unauthorized.

When no compliant alternative exists for one operation, the AI should continue independent parts of the task and mark only the affected operation as blocked. It must state what was actually inspected, changed and validated, and must not claim completion without evidence. A generic request to continue authorizes progress within existing project policy, but never authorizes an automatic PR merge or a change to protected repository settings.


## 25. ChatGPT–Codex division of work and handoff protocol

The Project Owner uses ChatGPT and Codex as complementary environments. ChatGPT remains the primary project coordinator and continuity owner; Codex is a specialist execution environment for tasks that materially benefit from direct repository-workspace access, multi-file editing or code execution. Neither environment replaces GitHub as the canonical source of truth.

### 25.1 Responsibilities

**ChatGPT — coordination, analysis and review**

- Maintain the project plan, durable context and session continuity against current repository evidence.
- Analyse requirements, source evidence already available in the conversation or repository, data semantics, risks and proposed changes.
- Perform lightweight GitHub inspection and supported GitHub-native operations when these are more efficient than using Codex.
- Decide whether a task should remain in ChatGPT or be handed to Codex; explain the reason in plain language.
- When Codex is appropriate, prepare a complete, ready-to-paste task prompt with scope, context, constraints and acceptance criteria.
- Review Codex's execution report, inspect relevant GitHub diffs/PRs and exact-head CI evidence, and select the next project step.
- Preserve the distinction between proposed, edited, committed, pushed, opened as a PR, merged and validated work.

**Codex — repository and implementation execution**

Use Codex when the task materially benefits from a repository workspace, multi-file inspection, code changes, deterministic scripts, test execution, generated-file updates, or detailed review of local artifacts that ChatGPT cannot inspect or execute directly.

Typical Codex tasks include:
- inspecting a large set of related repository files and tracing cross-file dependencies;
- implementing a bounded code, test, data-specification or documentation package;
- running focused tests, validators, generators and relevant quality checks;
- reviewing a complete diff and producing a reproducible technical execution report;
- inspecting source files or rendered artifacts when the required workspace capability is available.

Codex is not the default for simple explanations, analysis of content already supplied in the conversation, routine GitHub status checks available through the connector, or producing a report that ChatGPT can already prepare from verified evidence.

### 25.2 Efficient use of Codex

- Batch related technical work into one coherent task with a clear definition of done; avoid spending separate Codex sessions on trivial sequential steps.
- Do not repeat completed audits, reload unrelated project history or ask Codex to regenerate reports without a concrete evidence gap.
- Give Codex only the context required for the assigned task, including links and exact repository paths to authoritative project documents.
- Prefer focused tests during development and the repository's required full validation on the final candidate head.
- Do not use Codex merely to create a second summary of work already adequately documented in ChatGPT.
- If Codex is unavailable or its workspace cannot access the required repository state, report that limitation. Do not claim execution and do not silently substitute another executor to evade an explicit restriction.

### 25.3 Required handoff from ChatGPT to Codex

Every handoff prompt must state:
1. repository and target branch, plus the exact known base SHA or an instruction to verify the current remote base before editing;
2. the task objective and why Codex is the more efficient execution environment;
3. the relevant canonical documents, source paths, reports and prior decisions;
4. the exact in-scope and out-of-scope files or operations;
5. accepted owner decisions and unresolved questions, without inventing answers;
6. required tests, validators, generators and acceptance criteria;
7. safety boundaries: no direct push to protected `main`, no branch-protection changes, merge a PR automatically only after all six required checks pass on the exact final head, the branch is up to date with `main` and GitHub reports it mergeable; no data import, workflow dispatch or other separately gated mutation unless explicitly authorized;
8. the required final execution-report format.

Before editing, Codex must inspect the actual repository/workspace identity, branch, HEAD SHA and working-tree state. A Codex workspace is not automatically synchronized with GitHub and is not itself the source of truth. Never assume that a local or hosted workspace is current, clean or identical to remote `main`; preserve unrelated existing changes and stop if the target state cannot be established safely.

Codex must read the governing project documents for the assigned task, make only in-scope changes, inspect the complete final diff, run the applicable checks and report exact outcomes. Any validation performed before the final edit must be repeated when affected by that edit.

### 25.4 Required Codex completion report and return handoff

The completion report returned to ChatGPT must include:
- repository, branch, base SHA and final HEAD SHA;
- initial workspace state and any pre-existing changes that were preserved;
- files changed and a concise description of each change;
- commands, validators and tests actually run, with exact pass/fail results;
- checks not run and the reason;
- unresolved evidence gaps, assumptions and risks;
- commit and PR links, if created, plus current PR base/head SHAs;
- explicit confirmation of operations not performed, especially imports, workflow dispatches, protected-branch writes and merges.

The Project Owner can return this report and the relevant GitHub links to the existing ChatGPT conversation. A full transcript or a new general-purpose audit is not required. ChatGPT then verifies the report against repository and GitHub evidence before continuing.

### 25.5 Environment selection and approval boundaries

The Project Owner does not need to decide which environment is technically preferable. ChatGPT should state one of two clear instructions: continue here in ChatGPT, or switch to Codex and use the prepared prompt. Explain any required user action plainly.

A generic `kontynuuj` authorizes progress within the already approved project scope. It authorizes automatic PR merge once all six required `main` checks pass on the exact final PR head, the branch is zero commits behind current `main`, and GitHub reports clean mergeability. It does not authorize data-import/apply operations, separately gated workflow dispatches, branch-protection changes, or other irreversible operations. Never bypass a failed, pending, stale or missing required check; never change branch protection.

GitHub remains the canonical publication and review surface. Codex work is not considered delivered to the project until its branch/commit/PR state is verified on GitHub. Never claim that a local or ephemeral result has been published, merged or validated remotely without evidence.


## GitHub-first execution and cost constraints

- Work directly through the connected GitHub API and GitHub Actions when available; do not assume or create a local repository clone.
- Never use TinyFish or paid browser automation for this project. Do not ask the user to add funds, subscribe, or purchase browser credits.
- Prefer repository APIs and purpose-built GitHub Actions workflows. If a capability is unavailable, state the exact limitation and the smallest user action needed.
- Reuse committed source files, page extractions, evidence reports, and validated artifacts. Do not reprocess PDF pages or repeat source review when a reusable output already exists; verify its provenance and freshness first.
- Keep source preparation read-only and separate from write-back. Import only allowlisted, source-verified outputs after exact PR, base, artifact, checksum, and validation checks pass.
- Update canonical state and session continuity documentation in the same change package as applicable.


## 26. Standing Project Owner instruction — bulk data completion first (2026-12-18)

The Project Owner has explicitly directed the AI to use the most effective, bulk-oriented method for missing-data completion without requiring repeated reminders. This is a standing operating instruction, not a suggestion to revisit at each session.

For every continuation and every data-completion package, the AI shall:

1. Make actual canonical master-data growth the primary objective. Analysis, candidate counts, reports, documentation and tests are supporting work, not substitutes for valid master records.
2. Process the largest coherent batch supported by one source edition, model family, exact configuration scope and compatible evidence rules. Group multiple attributes and configurations into one logical package; do not create one-row or one-page PRs.
3. Reconcile all retained candidates in the selected batch against current master data and existing imports in one pass. Classify each candidate as already present, importable, unresolved, explicitly excluded or out of scope.
4. Import every source-verified missing fact in the same package in which it is established. Do not stop after producing a report when an approved, unambiguous import can be completed.
5. Keep unresolved facts out of factual master states. Use unknown only when the data contract explicitly represents a reviewed but unresolved state; never use it to imply unavailable or to fill an omission mechanically.
6. Prefer an import-bearing package. A report-only package is an exception and must state why no safe master-data rows can be added, with exact candidate counts by disposition.
7. Run focused checks during development, batch deterministic repairs, and run the complete six-check PR gate once on the final exact head. Do not repeat successful checks after unrelated edits.
8. Preserve all reusable outputs and resume from the exact residual subset. Reopen completed work only when source identity, configuration scope, master state, contract or user requirement has materially changed.
9. Report actual new master rows separately from candidates reviewed, duplicates removed, unresolved items and documentation/CI work. Track rolling 24-hour master-row growth.
10. Continue autonomously within the already approved model/source/package scope. Ask the Project Owner only for a genuine evidence, domain, permission or irreversible-action decision; do not ask for routine confirmation of the standing bulk-import method.

This standing instruction supersedes any earlier default that treated a generic continuation as insufficient authorization for source-verified bulk imports within the current approved project scope. It does not authorize guessed values, unsupported configuration projection, changes to main protection, bypassing required checks, or work outside the approved scope.

## 27. Canonical Polish attribute naming and comparison identity (2026-12-30)

1. Every active master attribute MUST have one canonical Polish name. English attribute names MUST NOT be exposed as the canonical user-facing name.
2. The canonical Polish name MUST be stored in data/master/attributes.csv; translating only in a renderer is not compliant.
3. Distinct active attribute codes MUST have distinct Polish names. If two codes describe the same concept, the owner-approved canonicalization process MUST select one writable canonical code and register legacy codes as read-only aliases. If their measurement basis, scope, units or semantics differ, they MUST remain separate and receive distinct Polish names.
4. Comparison renderers MUST group observations by canonical attribute identity, not by source label, source language or legacy alias. Original source labels and values MUST remain available in provenance fields.
5. Tests MUST validate the current canonical Polish registry and alias contract. Tests that assert superseded English names MUST be updated; they MUST NOT force the registry back to obsolete English labels.
6. Generated reports, model receipts, closure verifiers and other downstream contracts that intentionally compare attribute names MUST be regenerated or updated consistently with the canonical registry. Do not weaken unrelated evidence, provenance, source-integrity or state-transition checks.
7. Parameter values, units, measurement bases and source evidence MUST NOT be merged or rewritten merely to make labels appear consistent.
8. CI failures caused by stale expectations MUST be repaired at the stale contract. CI failures revealing a real semantic or data-integrity defect MUST be fixed in the implementation.

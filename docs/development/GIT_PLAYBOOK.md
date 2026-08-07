\# Git Playbook



> Version control standards for Aryntra Anveksha.



\---



\# Purpose



This document defines the Git workflow used throughout Aryntra Anveksha.



The objective is to maintain a repository whose history clearly reflects the engineering evolution of the project.



Every commit should represent a complete engineering capability.



The Git history should be understandable without reading the source code.



\---



\# Repository Philosophy



Git is more than version control.



It serves as:



\- Engineering history

\- Architecture evolution

\- Release history

\- Capability timeline

\- Knowledge preservation



Every commit contributes to the project's engineering story.



\---



\# Branch Strategy



Current development follows a single stable branch.



```

main

```



All completed and verified capabilities are merged directly into `main`.



Future collaborative development may introduce feature branches if required.



\---



\# Capability-Based Development



Development is organised around complete capabilities rather than arbitrary file changes.



Examples:



```

Engineering Foundation



↓



Domain Foundation



↓



Screening Workflow



↓



AI Screening Engine



↓



Dashboard Analytics



↓



Reports \& Export

```



Each capability is independently:



\- implemented

\- tested

\- documented

\- committed

\- released



\---



\# Commit Philosophy



One commit should represent one engineering capability.



Avoid combining unrelated changes.



Good examples:



```

feat(domain): implement healthcare domain model



feat(repository): add analytics query support



feat(analytics): implement dashboard analytics engine



feat(reports): implement reporting engine



feat(api): expose reporting endpoints



test(reports): add reporting test suite



docs(dashboard): document analytics architecture

```



Poor examples:



```

update project



fix stuff



changes



misc updates

```



Commit messages should explain \*what capability\* was added rather than listing modified files.



\---



\# Commit Categories



The following prefixes are used consistently throughout the project.



\## Features



```

feat(...)

```



New engineering capabilities.



\---



\## Fixes



```

fix(...)

```



Corrections to existing functionality.



\---



\## Refactoring



```

refactor(...)

```



Structural improvements without behavioural changes.



\---



\## Tests



```

test(...)

```



Automated testing additions.



\---



\## Documentation



```

docs(...)

```



Documentation updates.



\---



\## Chores



```

chore(...)

```



Maintenance tasks.



\---



\# Commit Order



Within a milestone, commits generally follow this sequence.



```

Architecture



↓



Core Capability



↓



Repository



↓



Service



↓



API



↓



Tests



↓



Documentation

```



Each commit should leave the repository in a buildable state.



\---



\# Versioning Strategy



Stable milestones receive semantic version tags.



Current timeline:



```

v0.1.0



Engineering Foundation



↓



v0.2.0



Domain Foundation



↓



v0.3.0



Screening Workflow



↓



v0.4.0



AI Screening Engine



↓



v0.4.1



Project Identity



↓



v0.5.0



Dashboard \& Analytics



↓



v0.6.0



Reports \& Export

```



Tags represent stable engineering baselines.



\---



\# Release Workflow



Every milestone follows the same release process.



```

Implementation Complete



↓



Tests Passing



↓



Documentation Updated



↓



git status



↓



Capability Commits



↓



git push



↓



Create Version Tag



↓



Push Tag

```



No release is created before documentation and testing are complete.



\---



\# Repository Health



Before every release verify:



```

git status

```



Expected output:



```

nothing to commit, working tree clean

```



The repository should be clean before creating a version tag.



\---



\# Documentation Synchronisation



Git history and documentation should always match.



Every completed milestone updates:



\- Architecture documents

\- Implementation report

\- Engineering log

\- Playbook (if conventions changed)

\- Lessons (if new knowledge emerged)



\---



\# Capability Preservation



Each engineering capability should be independently recoverable.



Examples:



```

Dashboard Analytics



↓



Single set of commits



↓



Single implementation report



↓



Single version baseline

```



This makes future maintenance, debugging, and rollback significantly easier.



\---



\# Engineering Timeline



Git history should tell a coherent engineering story.



Reading commits sequentially should reveal how Aryntra Anveksha evolved from:



```

Project Foundation



↓



Healthcare Domain



↓



Screening Workflow



↓



AI Integration



↓



Analytics



↓



Reporting



↓



Future Milestones

```



\---



\# Long-Term Principle



Git is treated as an engineering artifact rather than merely a source control system.



Every commit, tag, and release should contribute to a repository history that is:



\- Understandable

\- Modular

\- Recoverable

\- Well documented

\- Architecturally meaningful



A clean Git history is considered part of the project's engineering quality.


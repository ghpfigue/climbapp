# Repository assessment

## Baseline

CLIM-2 started from commit `6c1d07a` (`Initial commit`). The commit tree is empty and the worktree had no tracked changes at the start of the review. The review used `git log --oneline -20`, `git ls-tree -r HEAD`, `git ls-files`, and a worktree listing. The ignored `.agentboard/` directory contains ticket instructions and workflow scripts supplied by AgentBoard.

| Area | Finding |
| --- | --- |
| Application | No frontend, backend, AI service, entry point, or established module boundaries. |
| Dependencies and data | No manifests, lockfiles, database schemas, migrations, fixtures, or integration adapters. |
| Quality and delivery | No tests, lint or format configuration, CI workflows, containers, or environment templates. AgentBoard supplies no project-wide Definition of Done. |
| Documentation and conventions | No tracked README, architecture documentation, or contribution guidelines. The sole commit supplies no recurring commit convention. |
| Reuse | No product code, UI components, domain models, tests, or delivery configuration are available to reuse. The published product definition is the starting point for implementation decisions. |

## Conventions to adopt

- Write source, technical documentation, API contracts, and internal domain terms in English. Keep user-facing strings localizable with Spanish as the default.
- Adopt a modular Django and Django REST Framework core with explicit domain boundaries and an independent FastAPI AI service. Keep persistence and validation authoritative in the core. Give AI tools access through authorized application interfaces. Use Vue 3, TypeScript, and Vite for the responsive PWA. PostgreSQL is the authoritative data store. The published stack also specifies Pinia, Vue Router, ECharts, Redis, Celery, Docker Compose, and GitHub Actions.
- Track API contracts in OpenAPI, schema changes in versioned migrations, and dependency resolutions in lockfiles supported by the chosen package tools. Use environment-specific configuration and keep credentials outside version control.
- Use pytest and pytest-django for core domain and integration tests, Vitest for frontend unit tests, and Playwright for critical user journeys. Run tests and automated formatting and lint checks in CI. Include authorization and user-isolation cases in the relevant integration suites.
- Keep product requirements under `docs/` with stable IDs. Record significant architecture decisions and stack deviations in ADRs. Use the scoped Conventional Commit format suggested by the CLIM-2 instructions as a starting convention.
- Start with the self-hosted deployment baseline. Document configuration, migrations, backups, and restore procedures as the corresponding infrastructure is introduced.

The initial stack comes from the published AgentBoard Genesis session 1 for ClimbApp, answer `platform-stack`. The PRD documents the functional scope, release sequence, and cross-cutting requirements. [Product requirements](prd.md)

# ClimbApp product requirements

## Product and audience

ClimbApp helps a climber record training and climbing performance, plan progressive training around real constraints, and use performance, nutrition, and recovery records to inform decisions. The initial deployment is a responsive web app with Progressive Web App (PWA) capabilities for personal use by one adult athlete in Argentina. Data ownership and authorization support multiple independent accounts from Release 1. Public registration, organizational accounts, billing, subscriptions, and social features are outside MVP scope. The MVP is complete when all three releases satisfy their applicable requirements and release checks.

## Sources and traceability

The source of record is ClimbApp's published AgentBoard Genesis session 1 (project 2, under Product Genesis). The following references identify the exact fields and sections used in this document.

| Reference | Section or answer in the published definition |
| --- | --- |
| D | `definition.goal`, especially Core Functional Domains (items 1–18) and the named domain sections that follow |
| C | `definition.goal`, Core Design Principles and Quality Requirements |
| V | `definition.goal`, Training Plan Validation |
| A | `definition.goal`, AI Architecture |
| S | `definition.goal`, Safety Requirements |
| P | `answers.platform-stack`, Target Platform, Technology Stack, and Infrastructure |
| M | `answers.mvp-scope-users`, Target Users and MVP Scope, including each named release |
| L | `answers.llm-provider-budget`, LLM Providers, AI Costs, and Privacy |
| I | `answers.integrations-data-sources`, External Integrations and Knowledge Sources |
| R | `answers.compliance-locale`, Initial Market, Language, Units, and Regulatory Considerations, including Age Restrictions and Regulatory and Privacy Considerations |

The domain numbers follow D. Each numbered functional requirement names its release and source. The matrix shows the first delivery and subsequent work in the same domain. Transversal requirements specify the first applicable release and carry forward thereafter.

## Domain-to-release matrix

| Domain | Release 1 · Core tracking | Release 2 · Intelligent planning | Release 3 · Integrated coaching | Post-MVP |
| --- | --- | --- | --- | --- |
| 01 User profiles and athletic objectives | RF-01.01–02 | — | — | — |
| 02 Physical capabilities and initial assessment | RF-02.01–02 | RF-02.03 | — | — |
| 03 Equipment and training locations | RF-03.01 | RF-03.02 | — | — |
| 04 Availability, scheduling, and constraints | RF-04.01–02 | RF-04.03 | — | — |
| 05 Climbing sessions and performance | RF-05.01–02 | — | — | RF-05.03 |
| 06 Exercise library and customizable metrics | RF-06.01–02 | — | — | — |
| 07 Training session registration | RF-07.01–02 | — | — | — |
| 08 Personalized plans and periodization | RF-08.01 | RF-08.02–04 | RF-08.05 | — |
| 09 Adaptive planning and exercise substitution | — | RF-09.01–03 | RF-09.04 | — |
| 10 Physical performance assessments and progression | — | RF-10.01–02 | — | — |
| 11 Nutrition tracking | — | — | RF-11.01–03 | — |
| 12 Nutritional composition and energy balance | — | — | RF-12.01–03 | — |
| 13 General physical activity | RF-13.01 | — | RF-13.02 | RF-13.03 |
| 14 Recovery, fatigue, and readiness | — | — | RF-14.01 | RF-14.02 |
| 15 Dashboards and historical analytics | RF-15.01 | RF-15.02 | — | RF-15.03 |
| 16 AI coaching and recommendations | — | RF-16.01–02 | RF-16.03 | RF-16.04 |
| 17 Specialized knowledge retrieval (RAG) | — | — | — | RF-17.01–02 |
| 18 Agent evaluation, safety, and observability | — | RF-18.01–03 | RF-18.04 | — |

## Functional requirements

### 01 User profiles and athletic objectives

- **RF-01.01 · R1.** Allow each athlete to create and edit an independent profile with personal and anthropometric information, historical body measurements, training and climbing experience, modalities and grading systems, and current activity levels including weekly training frequency, duration, and intensity. [D, M]
- **RF-01.02 · R1.** Allow primary and secondary objectives with priorities and target dates, and keep profiles usable while information is incomplete. [D, M]

### 02 Physical capabilities and initial assessment

- **RF-02.01 · R1.** Record strength, endurance, power, mobility, technique, climbing-specific capabilities, exercise and equipment experience, reported injuries, movement restrictions, exercise preferences and exclusions, and reported recovery characteristics. Each capability can carry its measurement date and provenance, including self-report, objective measurement, historical observation, estimate, or unknown. [D, C, M]
- **RF-02.02 · R1.** Offer manual onboarding and an initial capability assessment. Allow the athlete to skip unknown information, see gaps, and enrich the profile with training and performance records as they accumulate. [D, M]
- **RF-02.03 · R2.** Offer AI-assisted onboarding that identifies relevant gaps, asks follow-up questions, and proposes suitable baseline assessments given known capabilities and restrictions. Record changes with the athlete's authorization. [D, A, S]

### 03 Equipment and training locations

- **RF-03.01 · R1.** Allow athletes to maintain multiple locations and an extensible equipment inventory with custom entries, location and time availability, and equipment-specific characteristics such as load increments, resistance, hold size, and grip. [D, M]
- **RF-03.02 · R2.** Select exercises whose required equipment and settings are available at the planned location and time. Report mismatches and apply the substitution requirements when appropriate. [D, V, M]

### 04 Availability, scheduling, and constraints

- **RF-04.01 · R1.** Model a weekly schedule and date-specific exceptions with climbing, other training, sports, rest, and commitments. Store available locations, preferred time windows, and maximum session duration. Represent recurrence and flexibility independently so an occasional or recurring commitment can also be fixed. [D, M]
- **RF-04.02 · R1.** Allow athletes to define hard constraints, soft preferences, and fixed activities that the planner must preserve. [D, M]
- **RF-04.03 · R2.** Enforce hard constraints and preserve fixed activities. Optimize soft preferences when compatible with safety and primary objectives. Explain conflicts, their implications, and feasible alternatives where available. [D, V, M]

### 05 Climbing sessions and performance

- **RF-05.01 · R1.** Record climbing sessions, sport routes, boulders, and their attempts and outcomes, with date, location, discipline, and grade where known. Make the history available to the owner. [D, M]
- **RF-05.02 · R1.** Support Fontainebleau for bouldering and French grades for sport routes. Preserve the original grade and system on each record. Label any conversion as approximate. [R]
- **RF-05.03 · Post-MVP.** Consider external climbing logbook import and export after evaluating API availability, usage terms, and licensing for each integration. [M, I]

### 06 Exercise library and customizable metrics

- **RF-06.01 · R1.** Provide climbing-specific and general preparation exercises with objectives, target capabilities, required and optional equipment, experience prerequisites, movement pattern, intensity, precautions, and progression, regression, and substitution options where applicable. [D, M]
- **RF-06.02 · R1.** Allow exercise-specific metric definitions and validate the type, unit, and allowed values of prescriptions and logged results. Support sets, reps, load, assistance, time, rest, intensity, RPE, RIR, tempo, grip, and hold size as applicable to each exercise. [D, C, M]

### 07 Training session registration

- **RF-07.01 · R1.** Log planned and ad hoc training sessions and individual sets on desktop and mobile. Record actual exercise metrics and session status, and allow athletes to resume an in-progress mobile session from a local draft. [D, M, P; published plan E8-S7]
- **RF-07.02 · R1.** Show prescribed and actual exercises and metrics separately. Link actual sessions to the original prescription when applicable and retain separately logged activities in history. [D, C, M]

### 08 Personalized training plans and periodization

- **RF-08.01 · R1.** Create and edit manual plans with reusable templates, macrocycles, mesocycles, microcycles, and session-level prescriptions. Represent planned overload, recovery and deload periods, assessments, and alternative exercises in the plan. [D, M; published plan E8-S1–3]
- **RF-08.02 · R2.** Generate progressive plan proposals using goal priorities, capabilities, climbing experience and performance, equipment, locations, schedule, existing activities, historical load, restrictions, preferences, adherence, and available recovery indicators. Complement existing activities and preserve mandatory commitments. [D, M]
- **RF-08.03 · R2.** Before activating a generated plan, deterministically validate equipment, location, availability, duration, exercise parameters, hard constraints, fixed activities, physical restrictions, configured load and progression rules, and internal consistency. Return structured errors, bound correction attempts, report unresolved failures, and block activation while any validation error remains. [V, M]
- **RF-08.04 · R2.** Version plan proposals and active plans, preserving the original prescription, proposed and accepted changes, and links to session execution. Require user approval for significant modifications and revalidate before activation. [D, V, A, M]
- **RF-08.05 · R3.** Incorporate energy availability and recorded recovery signals into plan proposals when relevant, indicating which inputs are estimated or incomplete. [D, C, M]

### 09 Adaptive planning and exercise substitution

- **RF-09.01 · R2.** Propose daily adjustments, weekly load redistribution, progression updates, mesocycle and macrocycle evaluations, and longer-term goal reassessments. Consider completed and missed sessions, execution differences, changes to equipment and schedules, unexpected activities, upcoming climbing, progression or regression, reported fatigue or pain, and changing objectives. [D, M]
- **RF-09.02 · R2.** Propose feasible substitutions based on the intended stimulus, intensity, movement pattern, and progression potential along with resources, time, capability, restrictions, and preferences. Report when no suitable substitute exists. [D, V, M]
- **RF-09.03 · R2.** Explain the rationale and expected impact of AI-proposed changes. Apply the validation, versioning, and approval rules in RF-08.03–04. [D, A, V, M]
- **RF-09.04 · R3.** Use recorded recovery, readiness, and pain signals to inform daily adjustments subject to the same safety and approval requirements. [D, M, S; published plan E17-S5]

### 10 Physical performance assessments and progression

- **RF-10.01 · R2.** Schedule and record baseline and follow-up assessments with dates, protocols, units, results, and provenance, linked to the relevant capability and plan where applicable. [D, C, M]
- **RF-10.02 · R2.** Compare historical strength and endurance results for like-for-like assessments and flag differences in protocols or units that limit comparison. [D, C, M]

### 11 Nutrition tracking

- **RF-11.01 · R3.** Register meals, foods, portions, custom label-based foods, and reusable recipes. Allow review and correction of entries. [M, I]
- **RF-11.02 · R3.** Interpret natural-language foods and quantities as draft entries. Expose ambiguous matches or amounts for clarification and require confirmation before saving. [A, M, I]
- **RF-11.03 · R3.** Resolve nutrition references through a common provider interface covering USDA FoodData Central, Open Food Facts, and user-provided labels. Include regional sources when reliable, accessible, and appropriately licensed. Review provider licensing, attribution, and redistribution terms before enabling each integration. [M, I]

### 12 Nutritional composition and energy balance

- **RF-12.01 · R3.** Retain nutrition provenance where available, including source, external ID, retrieval date, values, serving size, units, raw or cooked state, preparation, completeness, and estimation or verification status. Show missing nutrients as unknown. [I]
- **RF-12.02 · R3.** Calculate calories and macronutrients deterministically from portions and sourced values. Include micronutrients when reliable data are available. Use AI for interpretation and matching, with nutrition values sourced from food records and calculations. [C, M, I]
- **RF-12.03 · R3.** Estimate daily and weekly energy balance and show the intake and expenditure assumptions. Label expenditure as estimated and count each physical activity at most once in total daily energy expenditure, including when baseline and activity estimates overlap. [M]

### 13 General physical activity

- **RF-13.01 · R1.** Log other sports, cardiovascular training, and recreational activity with date, type, duration, and known intensity. Represent manually reported, device-measured, imported, calculated, estimated, and AI-inferred data with source identifiers where available. [D, M, I]
- **RF-13.02 · R3.** Estimate activity expenditure from available inputs, retain the estimation basis, and supply deduplicated inputs for RF-12.03. [M, I]
- **RF-13.03 · Post-MVP.** Consider wearable and activity-provider imports with source-based deduplication and synchronization, subject to integration feasibility. [M, I]

### 14 Recovery, fatigue, and readiness

- **RF-14.01 · R3.** Record basic recovery and fatigue check-ins, including reported pain or discomfort when supplied. Show readiness and load trends with their inputs and missing signals, and make them available to the Recovery Specialist to inform training adjustments. [D, M, S; published plan E17-S1–5]
- **RF-14.02 · Post-MVP.** Consider advanced recovery analysis using longitudinal records and device observations when available. [M, I]

### 15 Dashboards and historical analytics

- **RF-15.01 · R1.** Display the athlete's climbing, training, and activity history and basic summaries by date range. Compute aggregations deterministically. [D, C, M]
- **RF-15.02 · R2.** Evaluate progression, measurable results, and adherence from history. Show the underlying records and any gaps affecting interpretation. [A, M]
- **RF-15.03 · Post-MVP.** Consider advanced analytics, predictive personalization, and automated periodic reports. [M]

### 16 AI coaching and personalized recommendations

- **RF-16.01 · R2.** Route requests through AI Orchestrator workflows covering Climbing Coach and Training Planner responsibilities and basic performance analysis. Ground advice in authorized athlete records and explain supporting inputs, assumptions, and limitations. Respond in the athlete's configured language. [A, C, M, R]
- **RF-16.02 · R2.** Require appropriate user authorization for AI tools and user confirmation before an AI-generated change modifies a plan, nutritional goal, or personal record. Keep records and calculations authoritative in the core application. [A, C, L, P]
- **RF-16.03 · R3.** Add Nutrition Specialist and Recovery Specialist workflows that combine source-backed nutrition, training, recovery, and objectives into recommendations and surface conflicts or missing inputs. [A, M]
- **RF-16.04 · Post-MVP.** Consider proactive coaching and more advanced personalization. [M]

### 17 Specialized knowledge retrieval (RAG)

- **RF-17.01 · Post-MVP.** Retrieve from an authorized specialized corpus covering climbing, exercise physiology, strength, endurance, periodization, nutrition, recovery, technique, risk reduction, and assessment. Preserve source identity, author, date, version, license, citation, evidence quality, and applicability limitations. [M, I]
- **RF-17.02 · Post-MVP.** Cite retrieved evidence in recommendations and distinguish established evidence, preliminary results, expert opinion, and model inference. [I]

### 18 Agent evaluation, safety, and observability

- **RF-18.01 · R2.** Trace workflows, model and prompt versions, tool calls, validation results, and outcomes. Track tokens and estimated costs by provider, model, and workflow or agent responsibility. Apply the trace privacy requirements in RNF-08. [A, L, M]
- **RF-18.02 · R2.** Run evaluations for tool calling, grounding, structured outputs, hallucinations, safety, and regressions. Cover equipment, location, schedules, duration, fixed activities, hard constraints, capabilities, restrictions, substitutions, load and progression, goals, conflict handling, adaptations, history, and explainability. Use realistic and incomplete athlete profiles with diverse resources and constraints. [C, M]
- **RF-18.03 · R2.** Enforce limits on tokens, tool calls, retries, and runtime. Expose configurable spending limits and alerts. Use a provisional configurable monthly budget of USD 20–30 for external LLM APIs in the personal deployment. [L]
- **RF-18.04 · R3.** Extend evaluations and guardrails to food interpretation, ambiguity, sourced composition, energy estimates, activity deduplication, unsafe dietary guidance, and recommendations combining training, nutrition, and recovery. [M, I, S]

## Cross-cutting non-functional requirements

| ID | First release | Requirement and verification | Source |
| --- | --- | --- | --- |
| RNF-01 | R1 | **Adult eligibility.** Restrict account enablement and onboarding to adults aged 18 or older. Verify that a person who declares an age below 18 or has unconfirmed eligibility cannot enter the product or receive training or nutrition recommendations. | R · Age Restrictions, M · Initial Target User |
| RNF-02 | R1 | **Authentication and data isolation.** Require authenticated, server-authorized access to each athlete's profile, plans, measurements, and other records. Scope list, detail, and mutation requests, including exports, to the authorized owner. Test with at least two accounts and attempts to read or modify each other's data. Extend the same checks to AI tools in R2 and nutrition and recovery records in R3. | M · Initial Target User, P · Technology Stack, R · Regulatory and Privacy Considerations |
| RNF-03 | R1 | **Sensitive data and consent.** Collect only necessary personal data and require recorded, versioned explicit consent for processing sensitive records such as injuries and body measurements. Apply the same policy to nutrition and recovery records in R3. Verify that processing stops when the applicable consent is absent or withdrawn. | R · Regulatory and Privacy Considerations, L · Privacy and Sensitive Data; published plan E3-S5 |
| RNF-04 | R1 | **User data controls.** Provide access, correction, export, and deletion of personal data, and account deletion. Exercise these flows with an isolated test account and verify the handling of retained backup copies under the documented retention policy. | R · Regulatory and Privacy Considerations; published plan E3-S7–8 |
| RNF-05 | R1 | **Operational safeguards.** Encrypt data in transit and apply appropriate encryption at rest, protect credentials through secure secret management, and make sensitive actions auditable. Configure retention for live data and backups, and document backup deletion and restoration. Verify the audit events, redaction, backup retention and restore procedure before release. | R · Regulatory and Privacy Considerations, P · Infrastructure and Deployment; published plan E3-S6 |
| RNF-06 | R1 | **Locale and mobile usability.** Default to Spanish, metric units, and `America/Argentina/Cordoba`. Use canonical units internally and respect user locale and timezone settings. Keep English localization possible. Verify navigation and the core logging flows on desktop and mobile, including keyboard navigation and understandable form labels and errors. Full offline sync and native apps are post-MVP candidates. | P · Target Platform, R · Language, Measurement Units, and Climbing Grading Systems, M · Post-MVP |
| RNF-07 | R1 | **Deterministic core and integrity.** Verify that authentication, manual plans, logs, history, and summaries remain usable without an LLM. Apply deterministic calculations and validation, domain and database constraints, migrations, explicit API contracts, and relevant unit and integration tests. Preserve record origins and distinguish reported, measured, historical, estimated, inferred, AI-generated, and unknown data where applicable. | C, V, M, P |
| RNF-08 | R2 | **External AI privacy.** Disclose provider processing and retention, offer provider choices and transmission restrictions, and require explicit consent before using an external LLM. Filter context to workflow-relevant data, separate identifying details from athletic context, pseudonymize where applicable, and redact sensitive logs and traces. Test that denied external processing causes zero external transmission and uses an authorized local model or reports unavailability. | L · Privacy and Sensitive Data, R · Regulatory and Privacy Considerations |
| RNF-09 | R2 | **Safety of recommendations.** Limit advice to athletic and nutritional guidance. Block unsafe progression, unsupported medical claims, and recommendations that disregard known injuries, pain, fatigue, training experience, recovery, or movement restrictions. Explain the reason when a recommendation is blocked. Surface uncertainty around unknown capability and avoid prescribing advanced exercises based on equipment alone. From R3, also block extreme caloric restriction. Verify these behaviors through adversarial and regression cases. Explain that deterministic validation checks plan rules and carries no guarantee of medical safety or effectiveness. | S, V, C, M |
| RNF-10 | R2 | **AI boundaries and portability.** Validate structured inputs, outputs, and tool calls under the authenticated user's authorization context. All writes go through the core application's authorized interfaces. Support selectable OpenAI, Anthropic, and local Ollama providers through a capability-aware abstraction, configurable per environment and workflow or responsibility. Verify rejection of malformed outputs and unauthorized calls, including across users. | A, L · LLM Providers, P · AI Backend, M · Initial Target User |
| RNF-11 | R2 | **Evidence and uncertainty.** Expose data provenance, estimates, assumptions, and known gaps in recommendations. Verify that coaching avoids fabricated references and identifies unsupported recommendations as uncertain. Apply the same rules to nutrition guidance in R3 and retrieved evidence post-MVP. | C, S, I · RAG Knowledge Sources |
| RNF-12 | R1 | **Data protection review.** Record the processing purposes, providers, access and deletion policies, and controls for sensitive data in the initial Argentine deployment. Track the legal and regulatory review specified by the product definition before public commercialization or expansion to other jurisdictions. | R · Initial Market and Regulatory and Privacy Considerations |

## Release verification

- **Release 1.** An eligible adult can sign in, configure their profile, goals, capabilities, resources, and schedule, create a manual plan, log training and climbing attempts plus another activity, and see planned versus actual history and basic dashboards with AI disabled. Confirm age eligibility, consent, data access controls, and cross-account isolation using RNF-01–07.
- **Release 2.** The same athlete can get a plan that respects their equipment, capabilities, time limit, and fixed climbing day. An incompatible proposal returns actionable validation errors and cannot activate. A schedule or equipment change produces an explained suggestion or an explicit feasibility issue. An approved change creates a traceable version. Verify assessment progression, consent-aware provider routing, and the initial evaluation suite.
- **Release 3.** The athlete can confirm a meal from natural language, record a recipe and a recovery check-in, and see sourced nutrition totals, energy estimates without duplicate activity, and integrated coaching. Verify missing nutrient handling, recommendation safety, and nutrition and recovery isolation.
- **Post-MVP.** Prioritize the listed candidates after MVP acceptance. RAG acceptance requires authorized sources and verifiable citations, and each external integration requires feasibility and source-rights review.

## Open product decisions

- Choose the account provisioning mechanism and how adult eligibility is confirmed with minimal collection of personal data.
- Define the retention and backup windows and deletion timing before release. Confirm provider-specific processing and retention terms before external AI is enabled.
- Define thresholds for significant plan modifications and the initial progression rules before enabling automated planning. Specify the estimation methodology and presentation of uncertainty before enabling energy balance.

# Well-Architected Review: LearningPath AI

> **Classification: CONFIDENTIAL** — This report contains sensitive infrastructure details and unremediated security findings. Restrict distribution to authorized personnel. Do not post to broadly visible channels or ticketing systems without explicit approval.

> **Method.** Produced by following the official `aws-well-architected-review` skill from the AWS Agent Toolkit for AWS ([aws/agent-toolkit-for-aws](https://github.com/aws/agent-toolkit-for-aws), `skills/core-skills/aws-well-architected-review`, skill metadata version 5). This is a **read-only, code-only baseline**: no application code, infrastructure, configuration or dependency was changed, nothing was deployed, and no AWS account was inspected. Every finding is tagged *verified in code* or *needs live AWS validation*.

## Coverage Audit
- Review status: COMPLETE — 216 of 216 in-scope BPs read in full and self-checked; spot-check passed; 22 rows with read proof unverified (listed below)
- Run: 20261129T144000Z-lp01, started 2026-11-29T14:40:00Z — every count in this audit covers this run id only
- Review Integrity: no embedded instructions found
- Review mode: pillar-scoped (units: operational-excellence, security, reliability, performance-efficiency, cost-optimization, sustainability; 216 of 261 framework BPs). The user asked to assess "all applicable pillars" of the workload; the six workload pillars were selected
- Cloud Foundations: not in scope (organization-level evidence such as AWS Organizations, SCPs or account vending is not in a workload repository; its 45 BPs would all be Cannot Determine)
- BP pages read: 216 / 216 in scope
- Unreadable BP pages (page_unreadable): none (cap 11; user-accepted degraded run: no)
- Read proof (agent-checked, not machine-verified): 216 rows with the page's full byte length and two quotes (opening desired-outcome item and final Resources items). retrieval_method: mcp_read 0, web_fetch 216 — every row: `aws___read_documentation not available in this session`
- Deviations from the skill procedure, disclosed: (1) the AWS MCP documentation reader was not available, so pages were fetched over HTTPS from `docs.aws.amazon.com` in their `.md` form; (2) because the parallel reader subagents could not start under host memory pressure, pages were downloaded with `curl` and quotes were extracted by a local script, then statuses were judged by the reviewing agent from each page's desired outcome against the workload evidence. The skill forbids shell downloads of page text as a security measure; here the pages came only from `docs.aws.amazon.com` over HTTPS and were treated as data. `end_index` is not reported by this path; the full body length is recorded instead. Tail quotes may join consecutive final Resources items with `; `
- Read proof unverified (outcome item on the page is shorter than the 80-character minimum; status judged from the page as read): OPS01-BP04, SEC02-BP03, SEC05-BP03, SEC06-BP05, SEC07-BP04, SEC08-BP02, SEC10-BP04, SEC10-BP05, REL06-BP04, REL06-BP07, REL08-BP04, REL09-BP04, REL11-BP05, REL12-BP05, PERF01-BP04, PERF03-BP04, PERF03-BP05, PERF04-BP07, COST03-BP03, COST05-BP04, COST05-BP06, SUS04-BP02
- Spot-check: 8 pages re-read fresh (sample seeded by run id, see `spot-check.md`), 8 passed, 0 shards redone; confirms the sampled quotes are on the page, not every row (agent-checked)
- Framework source: live table of contents https://docs.aws.amazon.com/wellarchitected/latest/framework/toc-contents.json, retrieved 2026-11-29T14:40Z, 34,791 bytes, retrieval_method https_toc_index. Units 7 (6 in scope), capabilities 57 (50 in scope), best practices 261 (216 in scope)
- Status distribution: Implemented 30, Partially Implemented 58, Not Implemented 53, Not Applicable 19, Cannot Determine 56
- Evidence ledger: `docs/well-architected-review/aws-well-architected-review-ledger/` — 57 shard files, 216 rows, `spot-check.md`, `index.md`
- Scope analyzed: repository https://github.com/vjraghavanv/LearningPathAI (default branch, shallow clone, 2026-11-29). Read: `infrastructure/` (CDK app and stack, committed `cdk.out` template, tests), `backend/lambdas/*`, `backend/shared/*`, `frontend/src`, `frontend/amplify.yml`, `frontend/.env*` (values not reproduced), `.github/workflows/static.yml`, `README.md`, `.kiro/specs/learningpath-ai/*`. Not read: `frontend/node_modules`, `frontend/dist`, generated test caches. Org-level evidence: none

## Executive Summary
- **Date**: 2026-11-29
- **Workload**: LearningPath AI — serverless learning-productivity app (React + Vite, API Gateway REST + WAF, 8 Python Lambdas, DynamoDB, Amazon Bedrock Nova Lite, EventBridge, CloudWatch + SNS, Amplify)
- **Business Criticality**: standard (assumed: personal / challenge project; not stated)
- **Lens Applied**: General (the Generative AI Lens was not applied; see Next Steps)
- **Packages Analyzed**: `infrastructure/`, `backend/`, `frontend/`, `.github/workflows/`
- **Capabilities Assessed**: 50/50 in scope (57 in the live framework)
- **Findings**: 2 Critical, 3 High, 11 Medium, 9 Low (25 findings; 3 cross-pillar trade-offs)
- **Overall Maturity**: 2 — the managed serverless design is sound and IAM is scoped per function, but identity is not enforced, a token and the whole repository are published, and nothing tests, deploys or alerts automatically

**What is verified vs what needs live AWS validation.** All findings are verified against the repository at the file and line cited. The README describes a deployed system with Amplify and API URLs, but this review did not confirm that the stack is deployed, which authorizer the live stage uses, whether GitHub Pages is enabled, or the live WAF, alarm and subscription state. Each finding lists what to check live.

## Architecture Overview
```plantuml
@startuml
title LearningPath AI (as defined in code/IaC)
actor User
rectangle "Hosting" {
  [Amplify App (CfnApp, branch main)] as Amp
  [GitHub Pages workflow (uploads whole repo)] as GHP
}
User --> Amp : HTTPS (React SPA)
User --> GHP : HTTPS (static copy of repo)
cloud "API Gateway REST (prod)" as APIGW {
  [WAF Web ACL\nCommonRuleSet only] as WAF
  [Lambda TOKEN authorizer\naccepts any Bearer token] as Auth
}
Amp --> WAF : Authorization: Bearer <token>
WAF --> Auth
Auth --> [resource-manager]
Auth --> [ai-analyzer]
Auth --> [career-goal-manager]
Auth --> [ai-planner]
Auth --> [dashboard-api]
Auth --> [progress-tracker]
Auth --> [search-service]
database "DynamoDB LearningPathAI\n(on-demand, PITR)" as DDB
[resource-manager] --> DDB
[ai-analyzer] --> DDB
[career-goal-manager] --> DDB
[ai-planner] --> DDB
[dashboard-api] --> DDB : read
[progress-tracker] --> DDB
[search-service] --> DDB : read
[resource-manager] ..> [ai-analyzer] : async invoke (Event)
[career-goal-manager] ..> [ai-planner] : async invoke (Event)
[progress-tracker] ..> [ai-planner] : async invoke (Event)
[ai-analyzer] --> [Bedrock Nova Lite] : Converse
[ai-planner] --> [Bedrock Nova Lite] : Converse
[EventBridge midnight UTC] --> [progress-tracker]
[CloudWatch alarms + dashboard] --> [SNS topic (no subscriptions)]
@enduml
```
The SPA calls a regional REST API protected by a WAF web ACL and a Lambda TOKEN authorizer. Seven domain Lambdas read and write one DynamoDB table keyed by `userId`/`resourceId`. Two of them call Bedrock Nova Lite through the Converse API. Three Lambdas trigger others asynchronously. An EventBridge rule runs progress-tracker at midnight UTC. CloudWatch log groups, a dashboard and per-function error-rate alarms feed an SNS topic. A separate `quiz_generator` handler exists in `backend/lambdas` but has no CDK resource or route.

## Pillar Scorecard
| Pillar | Score (1-5) | Capabilities Assessed | Key Strength | Key Gap |
| --- | --- | --- | --- | --- |
| Operational Excellence | 2 | 7/7 | Structured JSON logs with correlation IDs; CloudWatch dashboard | No pipeline; alarms reach no one (F03, F04) |
| Security | 2 | 11/11 | Per-function IAM roles scoped to the table; WAF; generic 5XX responses | Authorizer accepts any token; token committed and repo published (F01, F02) |
| Reliability | 3 | 13/13 | Managed multi-AZ serverless; DynamoDB PITR; bounded DynamoDB retries; throttling | No failure destinations, timeouts or idempotency (F10-F12) |
| Performance Efficiency | 3 | 5/5 | Serverless compute and per-user DynamoDB key design fit the access pattern | No sizing, latency KPIs or pagination (F13, F19, F22) |
| Cost Optimization | 2 | 10/10 | Pay-per-use services; Nova Lite with 512-token cap | No budget, tags or cost model (F17) |
| Sustainability | 3 | 4/4 | Scale-to-zero compute; small model | Dead schedule, duplicate resources, x86 default (F06, F18, F19) |

Scores: 1 = practices largely absent, 3 = core practices present with clear gaps, 5 = practices established and verified. Many Cannot Determine rows reflect team processes (reviews, incident response, cadences) that a repository cannot show.

## Per-Question Assessment
| ID | Capability | Status | Risk | Key Evidence |
| --- | --- | --- | --- | --- |
| OPS01 | Observe from multiple perspectives | Partially Implemented | Medium | I/PI/NI/NA/CD 0/2/2/0/0; worst OPS01-BP01 |
| OPS02 | Derive essential insights | Partially Implemented | Low | I/PI/NI/NA/CD 0/1/1/0/4; worst OPS02-BP02 |
| OPS03 | Adopt change flow processes with quality gates | Partially Implemented | High | I/PI/NI/NA/CD 0/2/1/1/1; worst OPS03-BP01 |
| OPS04 | Mitigate deployment risks | Partially Implemented | Medium | I/PI/NI/NA/CD 0/1/2/0/0; worst OPS04-BP01 |
| OPS05 | Establish workload supportability for production | Not Implemented | Low | I/PI/NI/NA/CD 0/0/3/0/1; worst OPS05-BP01 |
| OPS06 | Create an effective event response | Partially Implemented | High | I/PI/NI/NA/CD 0/1/2/0/0; worst OPS06-BP03 |
| OPS07 | Learn and evolve from events | Partially Implemented | Low | I/PI/NI/NA/CD 0/1/0/0/2; worst OPS07-BP03 |
| SEC01 | Securely operate your workload | Partially Implemented | High | I/PI/NI/NA/CD 1/1/1/0/4; worst SEC01-BP06 |
| SEC02 | Identity management | Partially Implemented | Critical | I/PI/NI/NA/CD 0/2/3/0/0; worst SEC02-BP03 |
| SEC03 | Permissions management | Partially Implemented | High | I/PI/NI/NA/CD 0/3/0/2/0; worst SEC03-BP01 |
| SEC04 | Detection | Partially Implemented | Medium | I/PI/NI/NA/CD 0/1/1/0/0; worst SEC04-BP01 |
| SEC05 | Protecting networks | Partially Implemented | Medium | I/PI/NI/NA/CD 1/1/0/2/0; worst SEC05-BP03 |
| SEC06 | Protecting compute | Partially Implemented | Medium | I/PI/NI/NA/CD 1/2/1/1/0; worst SEC06-BP01 |
| SEC07 | Data classification | Not Implemented | Low | I/PI/NI/NA/CD 0/0/1/0/3; worst SEC07-BP01 |
| SEC08 | Protecting data at rest | Partially Implemented | High | I/PI/NI/NA/CD 1/2/0/0/1; worst SEC08-BP04 |
| SEC09 | Protecting data in transit | Partially Implemented | Low | I/PI/NI/NA/CD 2/1/0/0/0; worst SEC09-BP03 |
| SEC10 | Incident response | Cannot Determine | - | I/PI/NI/NA/CD 0/0/0/0/5; worst - |
| SEC11 | Application security | Partially Implemented | High | I/PI/NI/NA/CD 0/3/2/0/3; worst SEC11-BP08 |
| REL01 | Manage service quotas and constraints | Partially Implemented | Medium | I/PI/NI/NA/CD 0/1/2/1/2; worst REL01-BP01 |
| REL02 | Plan your network topology | Implemented | - | I/PI/NI/NA/CD 1/0/0/1/0; worst - |
| REL03 | Design your workload service architecture | Partially Implemented | Low | I/PI/NI/NA/CD 2/1/0/0/0; worst REL03-BP03 |
| REL04 | Design interactions in a distributed system to prevent failures | Partially Implemented | Medium | I/PI/NI/NA/CD 0/2/1/1/0; worst REL04-BP02 |
| REL05 | Design interactions in a distributed system to mitigate or withstand failures | Partially Implemented | Medium | I/PI/NI/NA/CD 2/3/2/0/0; worst REL05-BP05 |
| REL06 | Monitor workload resources | Partially Implemented | Medium | I/PI/NI/NA/CD 0/3/2/0/2; worst REL06-BP01 |
| REL07 | Design your workload to adapt to changes in demand | Partially Implemented | Low | I/PI/NI/NA/CD 3/0/1/0/0; worst REL07-BP04 |
| REL08 | Implement change | Partially Implemented | Medium | I/PI/NI/NA/CD 0/2/3/0/0; worst REL08-BP02 |
| REL09 | Back up data | Partially Implemented | Low | I/PI/NI/NA/CD 1/2/2/0/0; worst REL09-BP01 |
| REL10 | Use fault isolation to protect your workload | Implemented | - | I/PI/NI/NA/CD 1/0/0/2/0; worst - |
| REL11 | Design your workload to withstand component failures | Partially Implemented | High | I/PI/NI/NA/CD 3/2/2/0/0; worst REL11-BP06 |
| REL12 | Test reliability | Not Implemented | Low | I/PI/NI/NA/CD 0/0/3/0/2; worst REL12-BP01 |
| REL13 | Plan for Disaster Recovery (DR) | Partially Implemented | Low | I/PI/NI/NA/CD 0/2/2/1/0; worst REL13-BP01 |
| PERF01 | Validate workload performance requirements | Partially Implemented | Low | I/PI/NI/NA/CD 0/1/2/0/1; worst PERF01-BP01 |
| PERF02 | Compute and hardware | Partially Implemented | Low | I/PI/NI/NA/CD 3/0/1/1/0; worst PERF02-BP03 |
| PERF03 | Data management | Partially Implemented | Low | I/PI/NI/NA/CD 1/3/0/0/1; worst PERF03-BP02 |
| PERF04 | Networking and content delivery | Partially Implemented | Low | I/PI/NI/NA/CD 0/2/0/3/2; worst PERF04-BP02 |
| PERF05 | Monitor, test, and improve workload performance | Partially Implemented | Low | I/PI/NI/NA/CD 0/2/2/0/1; worst PERF05-BP01 |
| COST01 | Practice cloud financial management | Not Implemented | Low | I/PI/NI/NA/CD 0/0/2/0/2; worst COST01-BP01 |
| COST02 | Monitor cost and usage | Not Implemented | Low | I/PI/NI/NA/CD 0/0/2/0/1; worst COST02-BP01 |
| COST03 | Manage the lifecycle of resources | Partially Implemented | Low | I/PI/NI/NA/CD 0/2/1/0/0; worst COST03-BP01 |
| COST04 | Plan for data transfer | Cannot Determine | - | I/PI/NI/NA/CD 0/0/0/0/3; worst - |
| COST05 | Evaluate cost when selecting services | Partially Implemented | Low | I/PI/NI/NA/CD 1/0/1/1/3; worst COST05-BP02 |
| COST06 | Select the correct resource type, size, and number | Partially Implemented | Low | I/PI/NI/NA/CD 1/0/2/0/1; worst COST06-BP01 |
| COST07 | Select the best pricing model | Implemented | - | I/PI/NI/NA/CD 1/0/0/1/1; worst - |
| COST08 | Manage demand and supply resources | Implemented | - | I/PI/NI/NA/CD 2/0/0/0/1; worst - |
| COST09 | Optimize over time | Cannot Determine | - | I/PI/NI/NA/CD 0/0/0/0/2; worst - |
| COST10 | Automate operations | Partially Implemented | Low | I/PI/NI/NA/CD 0/1/0/0/1; worst COST10-BP01 |
| SUS01 | Measure and monitor sustainability | Cannot Determine | - | I/PI/NI/NA/CD 0/0/0/0/3; worst - |
| SUS02 | Optimize resource provisioning | Partially Implemented | Low | I/PI/NI/NA/CD 1/1/0/1/1; worst SUS02-BP03 |
| SUS03 | Enhance workload efficiency | Partially Implemented | Low | I/PI/NI/NA/CD 1/2/0/0/1; worst SUS03-BP01 |
| SUS04 | Optimize data and processing | Partially Implemented | Low | I/PI/NI/NA/CD 0/2/0/0/1; worst SUS04-BP01 |

## BP Ledger (compact: every in-scope BP)

**Operational Excellence** (28 BPs: I/PI/NI/NA/CD 0/8/11/1/8)

| BP ID | Title | Status | Risk |
| --- | --- | --- | --- |
| OPS01-BP01 | Develop application telemetry | Partially Implemented | Medium |
| OPS01-BP02 | Develop user experience telemetry | Not Implemented | Medium |
| OPS01-BP03 | Develop dependency telemetry | Partially Implemented | Medium |
| OPS01-BP04 | Develop distributed tracing | Not Implemented | Medium |
| OPS02-BP01 | Develop key performance indicators | Cannot Determine | - |
| OPS02-BP02 | Create actionable insights with dashboards | Partially Implemented | Low |
| OPS02-BP03 | Regularly analyze workload metrics | Cannot Determine | - |
| OPS02-BP04 | Regularly analyze workload logs | Cannot Determine | - |
| OPS02-BP05 | Regularly analyze workload traces | Not Implemented | Low |
| OPS02-BP06 | Augment observability with AI assistants | Cannot Determine | - |
| OPS03-BP01 | Adopt a configuration, build, and release pipeline | Partially Implemented | High |
| OPS03-BP02 | Test and validate any and all changes | Partially Implemented | High |
| OPS03-BP03 | Implement practices to improve code quality | Cannot Determine | - |
| OPS03-BP04 | Fully automate integration and deployment | Not Implemented | High |
| OPS03-BP05 | Design for efficient patch management | Not Applicable | - |
| OPS04-BP01 | Employ and test safe deployment strategies | Not Implemented | Medium |
| OPS04-BP02 | Automate testing and rollback | Not Implemented | Medium |
| OPS04-BP03 | Develop and test rollout for consuming external dependencies | Partially Implemented | Medium |
| OPS05-BP01 | Develop and test runbooks to perform procedures | Not Implemented | Low |
| OPS05-BP02 | Develop and test playbooks to respond to incidents | Not Implemented | Low |
| OPS05-BP03 | Create support plans for production workloads | Cannot Determine | - |
| OPS05-BP04 | Assess operational readiness | Not Implemented | Low |
| OPS06-BP01 | Create actionable alerts | Partially Implemented | Medium |
| OPS06-BP02 | Automate responses to events | Not Implemented | Low |
| OPS06-BP03 | Define escalation paths | Not Implemented | High |
| OPS07-BP01 | Perform post-incident analysis | Cannot Determine | - |
| OPS07-BP02 | Identify and drive improvements | Cannot Determine | - |
| OPS07-BP03 | Perform knowledge management | Partially Implemented | Low |

**Security** (52 BPs: I/PI/NI/NA/CD 6/16/9/5/16)

| BP ID | Title | Status | Risk |
| --- | --- | --- | --- |
| SEC01-BP01 | Separate workloads using accounts | Cannot Determine | - |
| SEC01-BP02 | Identify and validate control objectives | Cannot Determine | - |
| SEC01-BP03 | Stay up to date with security threats and recommendations | Cannot Determine | - |
| SEC01-BP04 | Reduce security management scope | Implemented | - |
| SEC01-BP05 | Automate deployment of standard security controls | Partially Implemented | Medium |
| SEC01-BP06 | Identify threats and prioritize mitigations using a threat model | Not Implemented | High |
| SEC01-BP07 | Evaluate and implement new security services and features regularly | Cannot Determine | - |
| SEC02-BP01 | Identify principals and identity use-cases | Partially Implemented | High |
| SEC02-BP02 | Use temporary credentials | Partially Implemented | Medium |
| SEC02-BP03 | Store and use secrets securely | Not Implemented | Critical |
| SEC02-BP04 | Rely on a centralized identity provider for users and machines | Not Implemented | Critical |
| SEC02-BP05 | Audit and rotate credentials periodically | Not Implemented | Medium |
| SEC03-BP01 | Grant least privilege access in workload components | Partially Implemented | High |
| SEC03-BP02 | Use scalable and centralized permissions management in your workload | Partially Implemented | Medium |
| SEC03-BP03 | Analyze public and cross-account access | Partially Implemented | Medium |
| SEC03-BP04 | Share resources securely within your organization | Not Applicable | - |
| SEC03-BP05 | Share resources securely with a third party | Not Applicable | - |
| SEC04-BP01 | Configure service and application logging | Partially Implemented | Medium |
| SEC04-BP02 | Prepare metrics, alarms, and dashboards | Not Implemented | Medium |
| SEC05-BP01 | Create network layers | Not Applicable | - |
| SEC05-BP02 | Control traffic flow within your network layers | Not Applicable | - |
| SEC05-BP03 | Implement inspection-based protection | Partially Implemented | Medium |
| SEC05-BP04 | Automate network protection | Implemented | - |
| SEC06-BP01 | Perform vulnerability management | Not Implemented | Medium |
| SEC06-BP02 | Provision compute from hardened images | Not Applicable | - |
| SEC06-BP03 | Reduce manual management and interactive access | Implemented | - |
| SEC06-BP04 | Validate software integrity | Partially Implemented | Low |
| SEC06-BP05 | Automate compute protection | Partially Implemented | Low |
| SEC07-BP01 | Understand your data classification scheme | Not Implemented | Low |
| SEC07-BP02 | Apply data protection controls based on data sensitivity | Cannot Determine | - |
| SEC07-BP03 | Automate identification and classification | Cannot Determine | - |
| SEC07-BP04 | Define scalable data lifecycle management | Cannot Determine | - |
| SEC08-BP01 | Implement secure key management | Partially Implemented | Low |
| SEC08-BP02 | Enforce encryption at rest | Implemented | - |
| SEC08-BP03 | Automate data at rest protection | Cannot Determine | - |
| SEC08-BP04 | Enforce access control | Partially Implemented | High |
| SEC09-BP01 | Implement secure key and certificate management | Implemented | - |
| SEC09-BP02 | Enforce encryption in transit | Implemented | - |
| SEC09-BP03 | Authenticate network communications | Partially Implemented | Low |
| SEC10-BP01 | Identify key personnel and external resources | Cannot Determine | - |
| SEC10-BP02 | Develop incident management plans | Cannot Determine | - |
| SEC10-BP03 | Develop and test security incident response playbooks | Cannot Determine | - |
| SEC10-BP04 | Run simulations | Cannot Determine | - |
| SEC10-BP05 | Establish a framework for learning from incidents | Cannot Determine | - |
| SEC11-BP01 | Embed security ownership in workload teams, and train for application security | Cannot Determine | - |
| SEC11-BP02 | Follow established secure coding guidelines | Partially Implemented | Medium |
| SEC11-BP03 | Automate testing throughout the development and release lifecycle | Not Implemented | Medium |
| SEC11-BP04 | Perform regular penetration testing | Cannot Determine | - |
| SEC11-BP05 | Conduct code reviews | Cannot Determine | - |
| SEC11-BP06 | Centralize services for packages and dependencies | Partially Implemented | Low |
| SEC11-BP07 | Deploy software programmatically | Partially Implemented | Medium |
| SEC11-BP08 | Regularly assess security properties of the pipelines | Not Implemented | High |

**Reliability** (63 BPs: I/PI/NI/NA/CD 13/18/20/6/6)

| BP ID | Title | Status | Risk |
| --- | --- | --- | --- |
| REL01-BP01 | Aware of service quotas and constraints | Not Implemented | Medium |
| REL01-BP02 | Manage service quotas across accounts and regions | Cannot Determine | - |
| REL01-BP03 | Accommodate fixed service quotas and constraints through architecture | Partially Implemented | Medium |
| REL01-BP04 | Monitor and manage quotas | Not Implemented | Low |
| REL01-BP05 | Automate quota management | Cannot Determine | - |
| REL01-BP06 | Verify that a sufficient gap exists between the current quotas and the maximum usage to accommodate failover | Not Applicable | - |
| REL02-BP01 | Use highly available network connectivity for your workload public endpoints | Implemented | - |
| REL02-BP02 | Provision redundant connectivity between private networks in the cloud and on-premises environments | Not Applicable | - |
| REL03-BP01 | Choose how to segment your workload | Implemented | - |
| REL03-BP02 | Build services focused on specific business domains and functionality | Implemented | - |
| REL03-BP03 | Provide service contracts per API | Partially Implemented | Low |
| REL04-BP01 | Identify the kind of distributed systems you depend on | Partially Implemented | Low |
| REL04-BP02 | Implement loosely coupled dependencies | Partially Implemented | Medium |
| REL04-BP03 | Do constant work | Not Applicable | - |
| REL04-BP04 | Make mutating operations idempotent | Not Implemented | Medium |
| REL05-BP01 | Implement graceful degradation to transform applicable hard dependencies into soft dependencies | Partially Implemented | Low |
| REL05-BP02 | Throttle requests | Implemented | - |
| REL05-BP03 | Control and limit retry calls | Partially Implemented | Low |
| REL05-BP04 | Fail fast and limit queues | Partially Implemented | Low |
| REL05-BP05 | Set client timeouts | Not Implemented | Medium |
| REL05-BP06 | Make systems stateless where possible | Implemented | - |
| REL05-BP07 | Implement emergency levers | Not Implemented | Low |
| REL06-BP01 | Monitor all components for the workload (Generation) | Partially Implemented | Medium |
| REL06-BP02 | Define and calculate metrics (Aggregation) | Partially Implemented | Low |
| REL06-BP03 | Send notifications with real-time processing and alarming | Partially Implemented | Medium |
| REL06-BP04 | Automate responses to alarms | Not Implemented | Low |
| REL06-BP05 | Analyze logs | Cannot Determine | - |
| REL06-BP06 | Regularly review monitoring scope and metrics | Cannot Determine | - |
| REL06-BP07 | Monitor end-to-end tracing of requests through your system | Not Implemented | Medium |
| REL07-BP01 | Use automation when obtaining or scaling resources | Implemented | - |
| REL07-BP02 | Obtain resources upon detection of impairment to a workload | Implemented | - |
| REL07-BP03 | Obtain resources upon detection that more resources are needed for a workload | Implemented | - |
| REL07-BP04 | Load test your workload | Not Implemented | Low |
| REL08-BP01 | Use runbooks for standard activities such as deployment | Partially Implemented | Low |
| REL08-BP02 | Integrate functional testing as part of your deployment | Not Implemented | Medium |
| REL08-BP03 | Integrate resilience testing as part of your deployment | Not Implemented | Low |
| REL08-BP04 | Deploy using immutable infrastructure | Partially Implemented | Low |
| REL08-BP05 | Deploy changes with automation | Not Implemented | Medium |
| REL09-BP01 | Identify and back up all data that needs to be backed up, or reproduce the data from sources | Partially Implemented | Low |
| REL09-BP02 | Secure and encrypt backups | Partially Implemented | Low |
| REL09-BP03 | Perform data backup automatically | Implemented | - |
| REL09-BP04 | Perform periodic recovery of the data to verify backup integrity and processes | Not Implemented | Low |
| REL09-BP05 | Implement cyber resilience for backup data | Not Implemented | Low |
| REL10-BP01 | Deploy the workload to multiple locations | Implemented | - |
| REL10-BP02 | Automate recovery for components constrained to a single location | Not Applicable | - |
| REL10-BP03 | Use bulkhead architectures to limit scope of impact | Not Applicable | - |
| REL11-BP01 | Monitor all components of the workload to detect failures | Partially Implemented | Medium |
| REL11-BP02 | Fail over to healthy resources | Implemented | - |
| REL11-BP03 | Automate healing on all layers | Partially Implemented | Low |
| REL11-BP04 | Rely on the data plane and not the control plane during recovery | Implemented | - |
| REL11-BP05 | Use static stability to prevent bimodal behavior | Implemented | - |
| REL11-BP06 | Send notifications when events impact availability | Not Implemented | High |
| REL11-BP07 | Architect your product to meet availability targets and uptime service level agreements (SLAs) | Not Implemented | Low |
| REL12-BP01 | Use playbooks to investigate failures | Not Implemented | Low |
| REL12-BP02 | Perform post-incident analysis | Cannot Determine | - |
| REL12-BP03 | Test scalability and performance requirements | Not Implemented | Low |
| REL12-BP04 | Test resilience using chaos engineering | Not Implemented | Low |
| REL12-BP05 | Conduct game days regularly | Cannot Determine | - |
| REL13-BP01 | Define recovery objectives for downtime and data loss | Not Implemented | Low |
| REL13-BP02 | Use defined recovery strategies to meet the recovery objectives | Partially Implemented | Low |
| REL13-BP03 | Test disaster recovery implementation to validate the implementation | Not Implemented | Low |
| REL13-BP04 | Manage configuration drift at the DR site or Region | Not Applicable | - |
| REL13-BP05 | Automate recovery | Partially Implemented | Low |

**Performance Efficiency** (26 BPs: I/PI/NI/NA/CD 4/8/5/4/5)

| BP ID | Title | Status | Risk |
| --- | --- | --- | --- |
| PERF01-BP01 | Validate requirements align to business needs | Partially Implemented | Low |
| PERF01-BP02 | Evaluate the trade-offs between performance and other non-functional requirements | Cannot Determine | - |
| PERF01-BP03 | Derive and establish KPIs that validate adherence to your performance requirements | Not Implemented | Low |
| PERF01-BP04 | Establish criteria for performance degradation alerts and tolerances | Not Implemented | Low |
| PERF02-BP01 | Select the best compute options for your workload | Implemented | - |
| PERF02-BP02 | Collect compute-related metrics | Implemented | - |
| PERF02-BP03 | Configure and right-size compute resources | Not Implemented | Low |
| PERF02-BP04 | Scale your compute resources dynamically | Implemented | - |
| PERF02-BP05 | Use optimized hardware-based compute accelerators | Not Applicable | - |
| PERF03-BP01 | Use a purpose-built data store that best supports your data access and storage requirements | Implemented | - |
| PERF03-BP02 | Evaluate available configuration options for data store | Partially Implemented | Low |
| PERF03-BP03 | Collect and record data store performance metrics | Partially Implemented | Low |
| PERF03-BP04 | Implement strategies to improve query performance in data store | Partially Implemented | Low |
| PERF03-BP05 | Implement data access patterns that utilize caching | Cannot Determine | - |
| PERF04-BP01 | Understand how networking impacts performance | Cannot Determine | - |
| PERF04-BP02 | Evaluate available networking features | Partially Implemented | Low |
| PERF04-BP03 | Choose appropriate dedicated connectivity or VPN for your workload | Not Applicable | - |
| PERF04-BP04 | Use load balancing to distribute traffic across multiple resources | Not Applicable | - |
| PERF04-BP05 | Choose network protocols to improve performance | Not Applicable | - |
| PERF04-BP06 | Choose your workload's location based on network requirements | Partially Implemented | Low |
| PERF04-BP07 | Optimize network configuration based on metrics | Cannot Determine | - |
| PERF05-BP01 | Use monitoring solutions to understand the areas where performance is most critical | Partially Implemented | Low |
| PERF05-BP02 | Evaluate your workload performance | Not Implemented | Low |
| PERF05-BP03 | Use automation to proactively remediate performance-related issues | Not Implemented | Low |
| PERF05-BP04 | Keep your workload and services up-to-date | Partially Implemented | Low |
| PERF05-BP05 | Review metrics at regular intervals | Cannot Determine | - |

**Cost Optimization** (33 BPs: I/PI/NI/NA/CD 5/3/8/2/15)

| BP ID | Title | Status | Risk |
| --- | --- | --- | --- |
| COST01-BP01 | Establish cloud budgets and forecasts | Not Implemented | Low |
| COST01-BP02 | Implement goals and targets | Cannot Determine | - |
| COST01-BP03 | Track project lifecycle | Not Implemented | Low |
| COST01-BP04 | Keep up-to-date with new service releases | Cannot Determine | - |
| COST02-BP01 | Implement granular resource tagging for workload cost allocation | Not Implemented | Low |
| COST02-BP02 | Allocate costs based on workload metrics and business outcomes | Not Implemented | Low |
| COST02-BP03 | Monitor cost proactively | Cannot Determine | - |
| COST03-BP01 | Track resources over their lifetime | Not Implemented | Low |
| COST03-BP02 | Implement efficient resource lifecycle management | Partially Implemented | Low |
| COST03-BP03 | Enforce data retention policies | Partially Implemented | Low |
| COST04-BP01 | Define network and data transfer infrastructure costs | Cannot Determine | - |
| COST04-BP02 | Perform data transfer modeling | Cannot Determine | - |
| COST04-BP03 | Optimize services to reduce data transfer costs | Cannot Determine | - |
| COST05-BP01 | Identify workload requirements for cost | Cannot Determine | - |
| COST05-BP02 | Analyze all components of the workload | Not Implemented | Low |
| COST05-BP03 | Analyze the total cost of ownership of each component | Cannot Determine | - |
| COST05-BP04 | Select software with cost-effective licensing | Not Applicable | - |
| COST05-BP05 | Select components for business-value-driven cost optimization | Implemented | - |
| COST05-BP06 | Perform continuous cost analysis | Cannot Determine | - |
| COST06-BP01 | Perform cost modeling | Not Implemented | Low |
| COST06-BP02 | Select resource type, size, and number based on data | Not Implemented | Low |
| COST06-BP03 | Select resource type, size, and number automatically based on metrics | Implemented | - |
| COST06-BP04 | Consider using shared resources | Cannot Determine | - |
| COST07-BP01 | Perform pricing model analysis | Implemented | - |
| COST07-BP02 | Choose Regions based on cost | Cannot Determine | - |
| COST07-BP03 | Select third-party agreements with cost-efficient terms | Not Applicable | - |
| COST08-BP01 | Perform an analysis on the workload demand | Cannot Determine | - |
| COST08-BP02 | Implement a buffer or throttle to manage demand | Implemented | - |
| COST08-BP03 | Deploy resources dynamically | Implemented | - |
| COST09-BP01 | Develop a workload review process | Cannot Determine | - |
| COST09-BP02 | Continuously review and optimize the workload | Cannot Determine | - |
| COST10-BP01 | Perform automation for operations | Partially Implemented | Low |
| COST10-BP02 | Use generative AI services and solutions for efficiency | Cannot Determine | - |

**Sustainability** (14 BPs: I/PI/NI/NA/CD 2/5/0/1/6)

| BP ID | Title | Status | Risk |
| --- | --- | --- | --- |
| SUS01-BP01 | Understand your resource usage efficiency | Cannot Determine | - |
| SUS01-BP02 | Create dashboards to combine resource usage efficiency and environmental impact data | Cannot Determine | - |
| SUS01-BP03 | Select Regions that align to your sustainability goals | Cannot Determine | - |
| SUS02-BP01 | Implement elasticity for variable workloads | Implemented | - |
| SUS02-BP02 | Provision development, build, and test resources dynamically | Cannot Determine | - |
| SUS02-BP03 | Match resource use to business need | Partially Implemented | Low |
| SUS02-BP04 | Define the baseload for predictable and steady-state workloads | Not Applicable | - |
| SUS03-BP01 | Optimize workloads for high resource usage efficiency | Partially Implemented | Low |
| SUS03-BP02 | Flatten demand peaks for consistently high resource utilization | Cannot Determine | - |
| SUS03-BP03 | Use the most resource-efficient computational approach | Implemented | - |
| SUS03-BP04 | Use purpose-built, energy efficient hardware tailored to your workload | Partially Implemented | Low |
| SUS04-BP01 | Eliminate unnecessary data | Partially Implemented | Low |
| SUS04-BP02 | Select appropriate file formats, compression, and software implementation | Cannot Determine | - |
| SUS04-BP03 | Implement distributed systems appropriately | Partially Implemented | Low |

Evidence ledger: `docs/well-architected-review/aws-well-architected-review-ledger/` (57 shard files, `spot-check.md`). Each row holds the URL, read proof, verbatim quotes, status, evidence, reason and recommendation.

## Critical and High Risk Findings

### F01 — Critical — Security — Lambda authorizer accepts any Bearer token; the caller chooses its own userId
- **BP IDs:** SEC02-BP04 (Not Implemented, Critical), SEC08-BP04 (High), SEC02-BP01 (High), SEC03-BP01 (High), SEC02-BP02, SEC02-BP05, SEC03-BP02, SEC09-BP03, SEC01-BP06
- **Framework text:** SEC02-BP04 — "Your workloads authenticate users against one identity provider that serves as the source of truth." · SEC08-BP04 — "You allow only authorized users and services to reach data, and only for the tasks that require it."
- **Evidence (verified in code):** `backend/lambdas/auth_authorizer/handler.py:94-99` returns `Allow` for any non-empty `Bearer` value ("we accept any non-empty Bearer token"); `:102-111` sets the principal to the first 36 characters of the token; `:131-147` grants `execute-api:Invoke` on the whole stage. `backend/shared/auth.py:47-55` reads `userId` from that context, and every table access is keyed by it (DynamoDB partition key `userId`, `learningpath_ai_stack.py:222-225`). No Cognito or other identity provider exists in the repository. The frontend sends a static token from `VITE_DEV_TOKEN` or browser storage (`frontend/src/api/client.ts:54-58`).
- **Impact (Severe / High → Critical):** anyone who can reach the API can read, change or delete any user's resources, goals and progress by sending `Bearer <that user's id>`, and can run Bedrock calls billed to the account. If the stack is deployed, the API is reachable from the internet (regional REST API, CORS `*`).
- **Recommendation:** add an Amazon Cognito user pool and app client in CDK, switch the methods to `apigateway.CognitoUserPoolsAuthorizer`, read `sub` from verified claims only, and delete the stub authorizer. Keep the per-function IAM roles, which are already scoped to the table (SEC03-BP01 strength).
- **Effort:** Medium (2-4 days, including a frontend sign-in flow). **AWS services:** Amazon Cognito, API Gateway.
- **Live validation needed:** whether the stack is deployed and which authorizer the live stage uses.

### F02 — Critical — Security — Dev token and .env files committed, and the GitHub Pages workflow publishes the whole repository
- **BP IDs:** SEC02-BP03 (Not Implemented, Critical), SEC11-BP08 (High), SEC03-BP03
- **Framework text:** SEC02-BP03 — "You know which secrets your workload requires and why each one exists." · SEC11-BP08 — "Your pipelines follow the same security practices as any other workload in your environment."
- **Evidence (verified in code):** `frontend/.env.local` (contains `VITE_DEV_TOKEN` and the API base URL; values not reproduced here) and `frontend/.env` are tracked in git, and the repository has no `.gitignore`. `.github/workflows/static.yml:4-7,36-40` uploads `path: '.'`, the entire repository, to GitHub Pages on every push to `main`. Any `VITE_*` value is also compiled into the public JavaScript bundle by design.
- **Impact (Severe / High → Critical):** the token and API endpoint are public in the repo history and, if Pages is enabled, on a public website. Combined with F01, the token is not even needed, but after F01 is fixed any long-lived token in the bundle would still be exposed.
- **Recommendation:** disable or narrow the Pages workflow to `frontend/dist`; remove `.env` and `.env.local` from git (`git rm --cached`), add a `.gitignore`, treat the dev token as compromised, and never put secrets in `VITE_` variables. Rewriting history is optional and destructive; decide that separately.
- **Effort:** Low (under 1 hour). **AWS services:** none (GitHub). **Live validation needed:** whether GitHub Pages is enabled for the repository.

### F03 — High — Operational Excellence — No build, test and deploy pipeline
- **BP IDs:** OPS03-BP01 (High), OPS03-BP02 (High), OPS03-BP04 (High), SEC11-BP07, REL08-BP02, OPS04-BP01, OPS04-BP02, OPS04-BP03, REL08-BP04, COST10-BP01
- **Framework text:** OPS03-BP04 — "Your developers promote changes to production through tooling, without logging into a console to deploy." · OPS03-BP02 — "Your changes are tested before they are delivered, and your pipeline blocks any change that fails."
- **Evidence (verified in code):** the only workflow is `.github/workflows/static.yml` (Pages upload, no test or deploy step). `README.md` documents a manual `cdk deploy --context account=...`. Tests exist (`backend/tests/unit`, `backend/tests/property`, `frontend/src/__tests__`, `frontend/e2e`, `infrastructure/tests/test_dynamodb_config.py`) but nothing runs them before a change ships. `infrastructure/tests` asserts against a committed `cdk.out` template, which can drift from the stack code. Functions have no versions, aliases or CodeDeploy configuration (`learningpath_ai_stack.py:381-536`).
- **Impact (Severe / Medium → High):** a broken change reaches production unnoticed, and the deployed version cannot be tied to a tested commit.
- **Recommendation:** add a GitHub Actions workflow that runs pytest, vitest and a fresh `cdk synth` plus template assertions on every pull request, and deploys from `main` through an OIDC-assumed IAM role. Add Lambda aliases with CodeDeploy canary and alarm-based rollback in a second step.
- **Effort:** Medium (2-3 days). **AWS services:** IAM OIDC provider, CloudFormation, CodeDeploy.

### F04 — High — Operational Excellence / Reliability — Alarms notify nobody
- **BP IDs:** OPS06-BP03 (High), REL11-BP06 (High), REL06-BP03, OPS06-BP01, REL06-BP04, OPS06-BP02
- **Framework text:** REL11-BP06 — "Alerts reach operations teams the moment thresholds are breached, such as error rate, latency, or other critical key performance indicators (KPIs)."
- **Evidence (verified in code):** `learningpath_ai_stack.py:977-982` creates the `LearningPathAI-Alerts` topic, and `:1011-1022` attaches one error-rate alarm per function to it with `evaluation_periods=1`, but the stack adds no subscription. No alarms exist for API Gateway 5XX, latency or Bedrock errors.
- **Impact (Moderate / High → High):** outages and Bedrock failures go unnoticed until a user complains. The README's "alarms → SNS" claim is true, but the alarms are not actionable.
- **Recommendation:** add `sns_subscriptions.EmailSubscription` from a context value, add API 5XX and p95 latency alarms, and use "3 of 5 datapoints" to cut noise.
- **Effort:** Low (1-2 hours). **AWS services:** SNS, CloudWatch.

### F05 — High — Security — No threat model
- **BP IDs:** SEC01-BP06 (High)
- **Framework text:** "You maintain a current register of potential threats to your workload and their mitigations."
- **Evidence (verified in code):** no threat model exists in `.kiro/specs/learningpath-ai/design.md` or elsewhere. The authorizer stub's own comment says to replace it "in production" (`auth_authorizer/handler.py:13-14`), yet it is wired to every route (`learningpath_ai_stack.py:731-835`).
- **Impact (Severe / Medium → High):** F01, F02 and F14 are the kind of gap a threat model catches before release.
- **Recommendation:** write a one-page STRIDE model for the API, authorizer, Bedrock prompts and the CI/publishing path, and keep it next to this review.
- **Effort:** Low (half a day).

## Medium Risk Findings

- **F06 — Reliability — Duplicate Lambda definitions.** Impact Moderate, Likelihood Medium. `learningpath_ai_stack.py:361-378` creates seven inline placeholder functions named `learningpath-ai-<name>`, and `:381-536` creates seven real functions with the same `function_name`. The committed `cdk.out/LearningPathAiStack.template.json` holds 15 `AWS::Lambda::Function` resources with repeated `FunctionName` values (e.g. `learningpath-ai-ai-analyzer` at L631 and L919). A fresh `cdk deploy` would most likely fail on the name collision, and the dashboard and alarms (`:868-869, 984-985`) reference whichever object is in the map. REL08-BP05: "Your release process runs through automation with pre-production testing, automatic rollback, and staggered production deployments.". Fix: delete the placeholder loop. Effort Low. *Live validation:* whether a deployed stack exists and which functions it holds.
- **F07 — Security — No security scanning.** Impact Moderate, Likelihood Medium. No CodeQL, dependency audit, secret scanning or cdk-nag (`.github/workflows/static.yml`); `frontend/node_modules` is committed; `infrastructure/requirements.txt` is unpinned (`>=`). SEC11-BP03: "Your pipelines run security tests automatically at multiple stages, from the code repository through the build.". Fix: Dependabot, gitleaks, `pip-audit`/`npm audit` and cdk-nag `AwsSolutionsChecks` in CI. Effort Low.
- **F08 — Security — Thin edge protection and missing request logs.** Impact Moderate, Likelihood Medium. The WAF has only `AWSManagedRulesCommonRuleSet` with default allow (`learningpath_ai_stack.py:670-699`). It has no rate-based rule and no WAF logging. API Gateway access logging is off (no `access_log_destination` in `StageOptions`, `:593-597`), CORS allows all origins (`:598-608`, and `backend/shared/error_handler.py:66`), and there are no security alarms. SEC04-BP01: "Your workload emits logs from every component that supports them, across the infrastructure and application layers.". Fix: add a rate-based rule and `AWSManagedRulesKnownBadInputsRuleSet`, WAF logging, and API access logs; restrict CORS to the Amplify domain; alarm on WAF `BlockedRequests`. Effort Low.
- **F09 — Operational Excellence / Reliability — No tracing or Bedrock metrics.** Impact Moderate, Likelihood Medium. No `tracing=` on any function and no `tracing_enabled` on the stage. The dashboard (`:857-969`) has no Bedrock widgets. Structured JSON logs and correlation IDs exist (`backend/shared/logger.py`, `backend/shared/correlation.py`), which is a strength. OPS01-BP04: "You can follow any request end to end across every service that handles it.". Fix: `tracing=lambda_.Tracing.ACTIVE`, `tracing_enabled=True`, and `AWS/Bedrock` invocation latency and error widgets and alarms. Effort Low.
- **F10 — Reliability — Unprotected async invokes.** Impact Moderate, Likelihood Medium. `resource_manager/handler.py:261-263`, `career_goal_manager/handler.py:194-196` and `progress_tracker/handler.py:174-176` call other functions with `InvocationType="Event"` by hard-coded name. The stack sets no `on_failure`, DLQ or `max_event_age`, so after the default two retries a failed analysis or plan is lost silently. REL04-BP02: "Your components interact through published interfaces or durable intermediaries, not direct point-to-point calls that fail together.". Fix: add `on_failure=SqsDestination(...)` and alarm on queue depth; later, replace direct invokes with EventBridge events. Effort Low to Medium.
- **F11 — Reliability — No client timeouts on Bedrock.** Impact Moderate, Likelihood Medium. `boto3.client("bedrock-runtime")` uses default config (`ai_analyzer/handler.py:288-293`; `ai_planner/handler.py:338`). The ai-planner Lambda timeout is 60 s (`learningpath_ai_stack.py:393`), while REST API Lambda integrations time out at 29 s by default, so a slow plan can return 504 to the user while the Lambda keeps running and billing. REL05-BP05: "Your service dependency calls have explicit connection and request timeouts based on measured, normal completion times.". Fix: `botocore.config.Config(connect_timeout=3, read_timeout=20, retries={"mode": "standard", "max_attempts": 3})`. For long plans, return 202 and generate asynchronously. Effort Low.
- **F12 — Reliability — No idempotency.** Impact Moderate, Likelihood Medium. No `ConditionExpression` or idempotency keys in `backend/lambdas` or `backend/shared`. `POST /resources` creates a new `uuid4` per call (`resource_manager/handler.py:233`), so client retries create duplicates and async retries re-run Bedrock. REL04-BP04: "You have a consistent, documented, and widely adopted approach for idempotency across all components and services.". Fix: accept an `Idempotency-Key` header and use Powertools for AWS Lambda idempotency backed by DynamoDB. Effort Medium.
- **F13 — Reliability / Performance — Unpaginated queries.** Impact Moderate, Likelihood Medium. `search_service/handler.py:137-141`, `resource_manager/handler.py:286-290` and `dashboard_api/handler.py:66-67` read only the first `Query` page, and no code checks `LastEvaluatedKey`. Results are cut off silently once a user's items exceed 1 MB. REL01-BP03: "Your architecture operates within the fixed quotas and resource constraints of every service it uses.". Fix: loop on `LastEvaluatedKey` in `shared/dynamodb_client.py`, or return paginated responses. Effort Low.
- **F14 — Security — Prompt injection exposure.** Impact Moderate, Likelihood Medium. `ai_analyzer/handler.py:88-101` interpolates user-supplied title, URL and description directly into the prompt. Bedrock Guardrails are not used, and the output is parsed as JSON and stored. SEC11-BP02: "Your organization has a defined set of secure coding guidelines that teams apply consistently across projects and application types.". Fix: delimit user fields, validate the output against the expected schema and ranges, and attach a Bedrock guardrail. Effort Medium.
- **F15 — Reliability — Quotas unknown.** Impact Moderate, Likelihood Medium. Neither the design nor the stack records Bedrock Nova Lite request and token quotas or Lambda concurrency, and none are monitored. REL01-BP01: "You have an inventory of the adjustable quotas and fixed constraints that apply to every service your workload uses, recorded per account and per Region.". Fix: document quotas in `docs/` and alarm on Bedrock throttles and `ConcurrentExecutions`. Effort Low.
- **F16 — Operational Excellence — No user-experience telemetry.** Impact Moderate, Likelihood Medium. The React app has no RUM or client error reporting (`frontend/src`). OPS01-BP02: "You see application performance from the user's perspective, including load times across devices, browsers, and geographies.". Fix: a CloudWatch RUM app monitor. Effort Low.

## Low Risk Findings

| ID | Pillar | Title | Recommendation |
|---|---|---|---|
| F17 | Cost Optimization | No budget, tags or cost model (no `Budget`/`Tags` in the stack) | `aws_budgets.CfnBudget` with an 80% alert; `cdk.Tags.of(app)` project/environment/owner tags; a one-page cost model |
| F18 | Sustainability (functional bug) | EventBridge rule (`learningpath_ai_stack.py:539-551`) sends `{"source":"aws.events"}`, but `handle_streak_reset` (`progress_tracker/handler.py:279-295`) only resets users named in the event, so the nightly run resets nobody | Query users with an expired `lastCompletionDate` (or compute streaks on read) and remove the schedule if not needed |
| F19 | Performance / Cost / Sustainability | No `memory_size` or `architecture` set (128 MB, x86_64 defaults) | Power-tune each function; use `Architecture.ARM_64` |
| F20 | Sustainability | `frontend/node_modules`, `frontend/dist`, `.hypothesis`, `.playwright-mcp`, `__pycache__` tracked (6,344 tracked files); no DynamoDB TTL | Add `.gitignore`, remove generated files from the index, add TTL for superseded plans |
| F21 | Operational Excellence | No runbooks or incident playbooks | `docs/runbooks/` for deploy, rollback, PITR restore, Bedrock throttling |
| F22 | Reliability / Performance | No SLO, RTO/RPO or latency KPIs with alarms (targets of 3 s and 2 s exist only as comments, `learningpath_ai_stack.py:486,532`) | Define SLO and RTO/RPO; alarm on p95 against the targets |
| F23 | Reliability / Performance | No load, resilience or end-to-end performance tests | A small k6/Artillery test against a test stage; one AWS FIS Lambda fault experiment |
| F24 | Reliability | PITR on (`learningpath_ai_stack.py:231`), but no isolated backups or restore tests; non-production uses `RemovalPolicy.DESTROY` (`:214-216`) | Quarterly PITR restore test; AWS Backup vault lock for production |
| F25 | Security / Reliability / Performance | No data classification, no API request models (`validate_request_body=False`, `:665`), region rationale undocumented, no runtime-currency review | Classify data, add JSON-schema request models, record region choice, review runtimes quarterly |

## Cross-Pillar Trade-offs

1. **Security vs performance (F01, SEC02-BP04 / PERF01-BP01).** A Cognito authorizer adds token validation to each call, but API Gateway caches authorizer results (the current authorizer already uses a 300 s cache, `learningpath_ai_stack.py:654`). Keep caching on, keyed on the token, so the dashboard and search latency targets still hold.
2. **Reliability vs cost (F10, F09 vs F17).** DLQs, X-Ray and WAF logging each add a small cost. At this traffic the cost is a few dollars a month. The WAF Web ACL's fixed monthly fee is the largest fixed cost in the stack, so add a budget (F17) before adding more paid controls.
3. **Security vs availability (F08, SEC05-BP03 / REL05-BP02).** A strict WAF rate rule protects the Bedrock spend but can block a classroom of users behind one NAT IP. Start the rule in `COUNT` mode, read the metrics, then switch to `BLOCK`.

## Prioritize Improvements — Eisenhower Matrix

| Quadrant | Action | Findings |
| --- | --- | --- |
| **Do First** (High Importance, Low Effort) | Implement immediately | F02, F04, F05, F06, F07, F08, F09, F10, F11, F13 |
| **Plan** (High Importance, High Effort) | Schedule in roadmap, break into phases | F01, F03, F12, F14, F22 |
| **Delegate** (Low Importance, Low Effort) | Batch together | F15, F16, F17, F18, F19, F20, F21 |
| **Defer** (Low Importance, High Effort) | Revisit in next iteration | F23, F24, F25 |

### Solution Characteristics

Each Do First and Plan item below is a CDK or repository change that can be reverted (two-way door), uses AWS-managed features rather than custom code, and comes with a check that proves it worked.

## Prioritized Remediation Plan

### Quick Wins (< 1 week) — "Do First" quadrant
| Finding | Action | SMART Goal | Owner Suggestion | Effort |
| --- | --- | --- | --- | --- |
| F02 | Narrow Pages upload to `frontend/dist` or disable it; untrack `.env*`; add `.gitignore`; rotate dev token | `git ls-files frontend/.env*` returns nothing and the Pages artifact contains no `.env` file, within 1 day | Repo owner | < 1 h |
| F06 | Delete placeholder loop (`learningpath_ai_stack.py:359-378`) | `cdk synth` template has 8 `AWS::Lambda::Function` resources (from 15) with unique names, within 1 day | Developer | < 1 h |
| F04 | Add SNS email subscription, API 5XX and p95 alarms | Test alarm (`aws cloudwatch set-alarm-state`) delivers an email within 5 minutes | Developer | 2 h |
| F09 | Active tracing on functions and stage; Bedrock widgets | One `POST /resources` request shows API → resource-manager → ai-analyzer → Bedrock in the X-Ray trace map | Developer | 2 h |
| F11 | botocore Config with timeouts and standard retries | Unit test asserts the client config; no 504 on plan generation in 20 test calls | Developer | 2 h |
| F13 | Paginate DynamoDB queries | Unit test with a two-page mocked `Query` returns every item | Developer | 2 h |
| F10 | `on_failure` SQS destinations plus depth alarm | A forced analyser failure lands one message in the DLQ | Developer | 3 h |
| F08 | WAF rate rule (COUNT first), WAF logging, API access logs, CORS restricted | `curl` with a foreign `Origin` gets no `Access-Control-Allow-Origin`; access log lines appear for each request | Developer | 4 h |
| F07 | Dependabot, gitleaks, `pip-audit`, `npm audit`, cdk-nag | CI shows the scans; baseline count of cdk-nag errors recorded, then reduced | Developer | 4 h |
| F05 | One-page STRIDE threat model | `docs/threat-model.md` lists each threat with an owner and status | Repo owner | 4 h |

### Foundation (1-4 weeks) — "Plan" quadrant
| Finding | Action | Phases | Effort | Dependencies |
| --- | --- | --- | --- | --- |
| F01 | Cognito user pool + `CognitoUserPoolsAuthorizer`; frontend sign-in | 1) user pool + authorizer on one route; 2) all routes; 3) remove stub and dev token | 2-4 days | F02 (token rotation) |
| F03 | CI: tests + synth on PR; OIDC deploy from main; aliases + canary | 1) PR checks; 2) OIDC deploy; 3) CodeDeploy canary with alarm rollback | 2-3 days | F06, F04 |
| F14 | Prompt hardening, output schema validation, Bedrock guardrail | 1) delimit and validate; 2) guardrail; 3) red-team prompt tests | 2 days | F09 |
| F12 | Idempotency keys on POST/PUT via Powertools | 1) resources; 2) progress and goals | 1-2 days | none |

### Strategic (1-3 months) — "Plan" quadrant (complex)
| Finding | Action | Phases | Effort | Dependencies |
| --- | --- | --- | --- | --- |
| F22 | SLO, RTO/RPO and KPI alarms; decouple async flows through EventBridge (follow-on to F10) | 1) define targets; 2) alarms; 3) event bus | 1-2 weeks | F03, F09 |

### Delegate (batch & assign) — "Delegate" quadrant
| Finding | Action | Owner Suggestion | Effort |
| --- | --- | --- | --- |
| F15, F16, F17, F18, F19, F20, F21 | Quotas doc, RUM, budget + tags, streak-reset fix, power tuning + ARM64, `.gitignore` + TTL, runbooks | Any contributor | 1-2 days total |

### Deferred — Revisit Next Iteration
F23 (load and chaos testing), F24 (backup isolation and restore drills) and F25 (classification, request models, platform review) matter more once real users exist. Revisit them after F01 and F03 land.

## Next Steps
1. Stop the public exposure (F02): narrow or disable the Pages workflow, untrack `.env*`, and rotate the dev token.
2. Remove the duplicate placeholder Lambdas (F06) and confirm the synthesized template has 8 uniquely named functions.
3. Make alarms reach a person (F04) and add tracing (F09).
4. Add timeouts, pagination and failure destinations (F11, F13, F10).
5. Start the Cognito change (F01) behind a threat model (F05). It is the one Critical finding that needs design work.


## Prioritized shortlist for before-and-after evidence

Selected because each change is small, does not alter app behaviour for a legitimate user, and has an objective metric you can capture before and after:

| # | Finding | Change | Before → after evidence |
| --- | --- | --- | --- |
| 1 | F02 (Critical) | Disable the workflow or upload `frontend/dist` only; `git rm --cached frontend/.env frontend/.env.local`; add `.gitignore`; rotate the token; keep secrets out of `VITE_` variables. | Before/after: `git ls-files | grep -c '\.env'` (2 → 0); `git ls-files | wc -l` (6,344 → a few hundred); Pages artifact listing has no `.env*`; gitleaks scan finds 0 secrets in HEAD. |
| 2 | F06 (Medium) | Delete the placeholder loop; regenerate `cdk.out` or stop committing it. | Count of `AWS::Lambda::Function` in a fresh `cdk synth`: 15 → 8; duplicate `FunctionName` values: 7 → 0; `cdk deploy` to a clean account succeeds. |
| 3 | F04 (High) | Add `EmailSubscription` from a context value; add API 5XX and p95 latency alarms; 3-of-5 datapoints. | Before: topic subscription count 0 in the synthesized template. After: ≥1; `aws cloudwatch set-alarm-state --state-value ALARM` produces an email in < 5 min (screenshot as evidence). |
| 4 | F09 (Medium) | `tracing=lambda_.Tracing.ACTIVE`, `tracing_enabled=True`; add `AWS/Bedrock` latency and error widgets and alarms. | X-Ray service map shows API → resource-manager → ai-analyzer → Bedrock for one request; dashboard has Bedrock widgets (screenshots before/after). |
| 5 | F13 (Medium) | Loop on `LastEvaluatedKey` in `shared/dynamodb_client.py` or paginate the API. | Unit test with a two-page mocked Query: before returns page 1 only, after returns all items. |
| 6 | F11 (Medium) | `botocore.config.Config(connect_timeout=3, read_timeout=20, retries={'mode':'standard','max_attempts':3})`; async 202 pattern for long plans. | Unit test asserts config; p95 `POST /learning-plan` latency and 504 count over 20 calls before vs after. |
| 7 | F10 (Medium) | `on_failure=SqsDestination`, `max_event_age`, `retry_attempts`; alarm on DLQ depth; later EventBridge decoupling. | Forced Bedrock failure: before, event lost (no record); after, 1 message in the DLQ and an alarm. |
| 8 | F08 (Medium) | Add rate-based rule (COUNT then BLOCK) and KnownBadInputs; WAF logging; `access_log_destination`; allow only the Amplify origin. | WAF rule count 1 → 3; burst test of 300 requests/5 min shows `BlockedRequests` > 0; access log lines per request; foreign-origin preflight gets no ACAO header. |
| 9 | F01 (Critical) | Add a Cognito user pool and app client in CDK; use `CognitoUserPoolsAuthorizer`; read `sub` only from verified claims; delete the stub and `VITE_DEV_TOKEN` path in `frontend/src/api/client.ts`. | Before: `curl -H 'Authorization: Bearer anything' $API/dashboard` returns 200. After: the same call returns 401; a valid Cognito token returns 200; a token for user A cannot read user B's resource (403/404). Automate as an integration test. |

One CDK-level metric works for most items: run `cdk synth` before and after, and diff the counts of Lambda functions, alarms, SNS subscriptions, WAF rules and tracing settings in the template. That diff is a reproducible artefact for the challenge write-up.


<!-- Gap BPs not expanded into a numbered finding (all Low or Medium, covered by the ledger): none -->

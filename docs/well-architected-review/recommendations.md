# LearningPath AI — Well-Architected Recommendations

> **Classification: CONFIDENTIAL.** Companion to `baseline-review.md` (run 20261129T144000Z-lp01). Nothing here has been implemented. Each recommendation cites its Well-Architected best-practice IDs in the baseline review's findings table.

Severity uses the skill's Impact × Likelihood matrix. *Evidence* is verified in code unless marked otherwise; the live deployment state was not checked.

## Summary

| ID | Severity | Pillar | Finding | Complexity | Quadrant |
| --- | --- | --- | --- | --- | --- |
| F01 | Critical | Security | The authorizer allows any non-empty Bearer token and uses the token text as the userId. | Medium (2-4 days) | Plan |
| F02 | Critical | Security | Env files with a dev token are committed, and the Pages workflow publishes the whole repository. | Low (< 1 hour) | Do First |
| F03 | High | Operational Excellence | No pipeline runs tests or deploys; production deploys are a manual `cdk deploy`. | Medium (2-3 days) | Plan |
| F04 | High | Operational Excellence / Reliability | Alarms publish to a topic with no subscribers; no API 5XX or latency alarms. | Low (1-2 hours) | Do First |
| F05 | High | Security | No threat model. | Low (half a day) | Do First |
| F06 | Medium | Reliability / Operational Excellence | Seven placeholder functions share `function_name` with seven real functions. | Low (< 1 hour) | Do First |
| F07 | Medium | Security | No dependency, secret or IaC scanning. | Low (half a day) | Do First |
| F08 | Medium | Security | WAF has only the Common rule set, no rate rule or logging; no API access logs; CORS allows all origins. | Low (half a day) | Do First |
| F09 | Medium | Operational Excellence / Reliability | No X-Ray tracing and no Bedrock dependency metrics. | Low (2 hours) | Do First |
| F10 | Medium | Reliability | Async invokes have no failure destination, DLQ or event-age limit. | Low to Medium (half a day) | Do First |
| F11 | Medium | Reliability | No client timeouts or retry config; ai-planner timeout 60 s behind a 29 s API integration. | Low (2 hours) | Do First |
| F12 | Medium | Reliability | Mutating operations are not idempotent. | Medium (1-2 days) | Plan |
| F13 | Medium | Reliability / Performance Efficiency | Queries read only the first page. | Low (2 hours) | Do First |
| F14 | Medium | Security | User text interpolated into prompts; no Guardrails or output validation. | Medium (2 days) | Plan |
| F15 | Medium | Reliability | Quotas not documented or monitored. | Low (2 hours) | Delegate |
| F16 | Medium | Operational Excellence | No user-experience telemetry. | Low (half a day) | Delegate |
| F17 | Low | Cost Optimization | No budget, tags or cost model. | Low (2 hours) | Delegate |
| F18 | Low | Sustainability (functional bug) | Nightly rule sends no user IDs, so the reset does nothing. | Low (2 hours) | Delegate |
| F19 | Low | Performance / Cost / Sustainability | Memory and architecture never chosen (128 MB, x86_64). | Low (half a day) | Delegate |
| F20 | Low | Sustainability | Generated files tracked; no TTL. | Low (1 hour) | Delegate |
| F21 | Low | Operational Excellence | No runbooks or playbooks. | Low (half a day) | Delegate |
| F22 | Low | Reliability / Performance Efficiency | No SLO, RTO/RPO or latency KPIs with alarms. | Low to Medium | Plan |
| F23 | Low | Reliability / Performance Efficiency | No load, resilience or end-to-end performance tests. | Medium | Defer |
| F24 | Low | Reliability | PITR on but backups not isolated; restores untested. | Medium | Defer |
| F25 | Low | Security / Reliability / Performance | No data classification, request models or region/runtime review. | Low to Medium | Defer |

## F01 — Critical — The authorizer allows any non-empty Bearer token and uses the token text as the userId.

- **Finding:** The authorizer allows any non-empty Bearer token and uses the token text as the userId.
- **Affected component:** API Gateway Lambda TOKEN authorizer; all Lambdas; DynamoDB
- **AWS Well-Architected pillar:** Security (BPs: SEC02-BP04, SEC08-BP04, SEC02-BP01, SEC02-BP02, SEC02-BP05, SEC03-BP01, SEC03-BP02, SEC01-BP06, SEC09-BP03)
- **Risk and potential impact:** Impact Severe, Likelihood High. Any caller can read, change or delete another user's data and run Bedrock calls at the account's cost.
- **Evidence from the repository:** `backend/lambdas/auth_authorizer/handler.py:94-99,102-111,131-147`; `backend/shared/auth.py:47-55`; no Cognito in `infrastructure/learningpath_ai/learningpath_ai_stack.py`
- **Recommended remediation:** Add a Cognito user pool and app client in CDK; use `CognitoUserPoolsAuthorizer`; read `sub` only from verified claims; delete the stub and `VITE_DEV_TOKEN` path in `frontend/src/api/client.ts`.
- **Implementation complexity:** Medium (2-4 days)
- **How improvement can be measured:** Before: `curl -H 'Authorization: Bearer anything' $API/dashboard` returns 200. After: the same call returns 401; a valid Cognito token returns 200; a token for user A cannot read user B's resource (403/404). Automate as an integration test.

## F02 — Critical — Env files with a dev token are committed, and the Pages workflow publishes the whole repository.

- **Finding:** Env files with a dev token are committed, and the Pages workflow publishes the whole repository.
- **Affected component:** GitHub repository; `.github/workflows/static.yml`; frontend env files
- **AWS Well-Architected pillar:** Security (BPs: SEC02-BP03, SEC11-BP08, SEC03-BP03)
- **Risk and potential impact:** Impact Severe, Likelihood High. Token, API URL and all source are public on every push.
- **Evidence from the repository:** `frontend/.env.local`, `frontend/.env` tracked (values redacted); no `.gitignore`; `.github/workflows/static.yml:36-40` `path: '.'`
- **Recommended remediation:** Disable the workflow or upload `frontend/dist` only; `git rm --cached frontend/.env frontend/.env.local`; add `.gitignore`; rotate the token; keep secrets out of `VITE_` variables.
- **Implementation complexity:** Low (< 1 hour)
- **How improvement can be measured:** Before/after: `git ls-files | grep -c '\.env'` (2 → 0); `git ls-files | wc -l` (6,344 → a few hundred); Pages artifact listing has no `.env*`; gitleaks scan finds 0 secrets in HEAD.

## F03 — High — No pipeline runs tests or deploys; production deploys are a manual `cdk deploy`.

- **Finding:** No pipeline runs tests or deploys; production deploys are a manual `cdk deploy`.
- **Affected component:** Delivery process (CI/CD), tests, CDK
- **AWS Well-Architected pillar:** Operational Excellence (BPs: OPS03-BP01, OPS03-BP02, OPS03-BP04, SEC11-BP07, REL08-BP02, OPS04-BP01, OPS04-BP02, OPS04-BP03, REL08-BP04, COST10-BP01)
- **Risk and potential impact:** Impact Severe, Likelihood Medium. Broken changes reach production; deployed code cannot be traced to a tested commit.
- **Evidence from the repository:** Only `.github/workflows/static.yml` exists; `README.md` manual deploy steps; functions without aliases `learningpath_ai_stack.py:381-536`
- **Recommended remediation:** GitHub Actions: on PR run pytest, vitest and `cdk synth` + assertions; on `main` deploy with an OIDC-assumed role; then Lambda aliases with CodeDeploy canary and alarm rollback.
- **Implementation complexity:** Medium (2-3 days)
- **How improvement can be measured:** Before: 0 automated checks on a PR. After: required checks visible on every PR; a deliberately failing test blocks merge; deploy run ID recorded per release; canary rollback demonstrated by an injected error.

## F04 — High — Alarms publish to a topic with no subscribers; no API 5XX or latency alarms.

- **Finding:** Alarms publish to a topic with no subscribers; no API 5XX or latency alarms.
- **Affected component:** CloudWatch alarms; SNS topic `LearningPathAI-Alerts`
- **AWS Well-Architected pillar:** Operational Excellence / Reliability (BPs: OPS06-BP03, REL11-BP06, REL06-BP03, OPS06-BP01, REL06-BP04, OPS06-BP02)
- **Risk and potential impact:** Impact Moderate, Likelihood High. Failures go unnoticed.
- **Evidence from the repository:** `learningpath_ai_stack.py:977-982` topic, `:1011-1022` alarms (`evaluation_periods=1`); no subscription
- **Recommended remediation:** Add `EmailSubscription` from a context value; add API 5XX and p95 latency alarms; 3-of-5 datapoints.
- **Implementation complexity:** Low (1-2 hours)
- **How improvement can be measured:** Before: topic subscription count 0 in the synthesized template. After: ≥1; `aws cloudwatch set-alarm-state --state-value ALARM` produces an email in < 5 min (screenshot as evidence).

## F05 — High — No threat model.

- **Finding:** No threat model.
- **Affected component:** Whole workload
- **AWS Well-Architected pillar:** Security (BPs: SEC01-BP06)
- **Risk and potential impact:** Impact Severe, Likelihood Medium. Identity, prompt and pipeline threats were not caught before release.
- **Evidence from the repository:** No threat model in `.kiro/specs/learningpath-ai/design.md`; stub authorizer wired to all routes `learningpath_ai_stack.py:731-835`
- **Recommended remediation:** Write a one-page STRIDE model (`docs/threat-model.md`) covering API, authorizer, Bedrock prompts, data and CI.
- **Implementation complexity:** Low (half a day)
- **How improvement can be measured:** Document exists with each threat mapped to a finding ID and status; count of open High/Critical threats tracked over time.

## F06 — Medium — Seven placeholder functions share `function_name` with seven real functions.

- **Finding:** Seven placeholder functions share `function_name` with seven real functions.
- **Affected component:** CDK stack Lambda definitions
- **AWS Well-Architected pillar:** Reliability / Operational Excellence (BPs: REL08-BP05, OPS05-BP04, COST03-BP01, COST03-BP02, SUS03-BP01, SUS04-BP03)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. A fresh deploy is likely to fail on the name collision; wasted resources.
- **Evidence from the repository:** `learningpath_ai_stack.py:359-378` vs `:381-536`; `infrastructure/cdk.out/LearningPathAiStack.template.json` has 15 `AWS::Lambda::Function` resources with repeated names (e.g. L631/L919)
- **Recommended remediation:** Delete the placeholder loop; regenerate `cdk.out` or stop committing it.
- **Implementation complexity:** Low (< 1 hour)
- **How improvement can be measured:** Count of `AWS::Lambda::Function` in a fresh `cdk synth`: 15 → 8; duplicate `FunctionName` values: 7 → 0; `cdk deploy` to a clean account succeeds.

## F07 — Medium — No dependency, secret or IaC scanning.

- **Finding:** No dependency, secret or IaC scanning.
- **Affected component:** CI; dependencies
- **AWS Well-Architected pillar:** Security (BPs: SEC11-BP03, SEC06-BP01, SEC11-BP06, SEC06-BP04, SEC06-BP05, SEC01-BP05)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Known-vulnerable packages and misconfigurations ship unnoticed.
- **Evidence from the repository:** `.github/workflows/static.yml` has no scan step; `frontend/node_modules` committed; `infrastructure/requirements.txt` unpinned
- **Recommended remediation:** Dependabot; gitleaks; `pip-audit` and `npm audit`; cdk-nag `AwsSolutionsChecks` Aspect.
- **Implementation complexity:** Low (half a day)
- **How improvement can be measured:** Baseline counts of cdk-nag errors, npm/pip advisories and gitleaks hits recorded now, then shown reduced after fixes.

## F08 — Medium — WAF has only the Common rule set, no rate rule or logging; no API access logs; CORS allows all origins.

- **Finding:** WAF has only the Common rule set, no rate rule or logging; no API access logs; CORS allows all origins.
- **Affected component:** AWS WAF Web ACL; API Gateway stage; CORS
- **AWS Well-Architected pillar:** Security (BPs: SEC05-BP03, SEC04-BP01, SEC04-BP02)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Abuse of Bedrock-backed routes is not rate limited at the edge and cannot be investigated.
- **Evidence from the repository:** `learningpath_ai_stack.py:670-699` WAF; `:593-597` stage without access logs; `:598-608` CORS `ALL_ORIGINS`; `backend/shared/error_handler.py:66`
- **Recommended remediation:** Add rate-based rule (COUNT then BLOCK) and KnownBadInputs; WAF logging; `access_log_destination`; allow only the Amplify origin.
- **Implementation complexity:** Low (half a day)
- **How improvement can be measured:** WAF rule count 1 → 3; burst test of 300 requests/5 min shows `BlockedRequests` > 0; access log lines per request; foreign-origin preflight gets no ACAO header.

## F09 — Medium — No X-Ray tracing and no Bedrock dependency metrics.

- **Finding:** No X-Ray tracing and no Bedrock dependency metrics.
- **Affected component:** Lambda functions; API stage; CloudWatch dashboard
- **AWS Well-Architected pillar:** Operational Excellence / Reliability (BPs: OPS01-BP01, OPS01-BP03, OPS01-BP04, REL06-BP07, REL06-BP01, REL11-BP01, OPS02-BP02, OPS02-BP05, REL06-BP02)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Slow or failing async chains cannot be diagnosed.
- **Evidence from the repository:** No `tracing=` in `learningpath_ai_stack.py:361-585`; dashboard `:857-969` without Bedrock widgets
- **Recommended remediation:** `tracing=lambda_.Tracing.ACTIVE`, `tracing_enabled=True`; add `AWS/Bedrock` latency and error widgets and alarms.
- **Implementation complexity:** Low (2 hours)
- **How improvement can be measured:** X-Ray service map shows API → resource-manager → ai-analyzer → Bedrock for one request; dashboard has Bedrock widgets (screenshots before/after).

## F10 — Medium — Async invokes have no failure destination, DLQ or event-age limit.

- **Finding:** Async invokes have no failure destination, DLQ or event-age limit.
- **Affected component:** resource-manager, career-goal-manager, progress-tracker async invokes
- **AWS Well-Architected pillar:** Reliability (BPs: REL04-BP02, REL05-BP04, REL11-BP03, REL04-BP01)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Failed analyses and plans are dropped silently.
- **Evidence from the repository:** `resource_manager/handler.py:261-263`; `career_goal_manager/handler.py:194-196`; `progress_tracker/handler.py:174-176`; no `on_failure` in the stack
- **Recommended remediation:** `on_failure=SqsDestination`, `max_event_age`, `retry_attempts`; alarm on DLQ depth; later EventBridge decoupling.
- **Implementation complexity:** Low to Medium (half a day)
- **How improvement can be measured:** Forced Bedrock failure: before, event lost (no record); after, 1 message in the DLQ and an alarm.

## F11 — Medium — No client timeouts or retry config; ai-planner timeout 60 s behind a 29 s API integration.

- **Finding:** No client timeouts or retry config; ai-planner timeout 60 s behind a 29 s API integration.
- **Affected component:** Bedrock clients in ai-analyzer, ai-planner; API integration
- **AWS Well-Architected pillar:** Reliability (BPs: REL05-BP05, REL05-BP03, REL05-BP01, REL05-BP07)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Users see 504 while Lambda keeps running and billing.
- **Evidence from the repository:** `ai_analyzer/handler.py:288-293`; `ai_planner/handler.py:338`; `learningpath_ai_stack.py:393`
- **Recommended remediation:** `botocore.config.Config(connect_timeout=3, read_timeout=20, retries={'mode':'standard','max_attempts':3})`; async 202 pattern for long plans.
- **Implementation complexity:** Low (2 hours)
- **How improvement can be measured:** Unit test asserts config; p95 `POST /learning-plan` latency and 504 count over 20 calls before vs after.

## F12 — Medium — Mutating operations are not idempotent.

- **Finding:** Mutating operations are not idempotent.
- **Affected component:** POST/PUT handlers
- **AWS Well-Architected pillar:** Reliability (BPs: REL04-BP04)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Retries create duplicate resources and repeat Bedrock calls.
- **Evidence from the repository:** `resource_manager/handler.py:233` new uuid4 per call; no ConditionExpression in `backend/`
- **Recommended remediation:** `Idempotency-Key` header with Powertools idempotency (DynamoDB persistence).
- **Implementation complexity:** Medium (1-2 days)
- **How improvement can be measured:** Same POST sent twice with one key: before 2 items, after 1 item and identical response.

## F13 — Medium — Queries read only the first page.

- **Finding:** Queries read only the first page.
- **Affected component:** search-service, resource-manager, dashboard-api queries
- **AWS Well-Architected pillar:** Reliability / Performance Efficiency (BPs: REL01-BP03, PERF03-BP04)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Results silently truncated past 1 MB per user.
- **Evidence from the repository:** `search_service/handler.py:137-141`; `resource_manager/handler.py:286-290`; `dashboard_api/handler.py:66-67`
- **Recommended remediation:** Loop on `LastEvaluatedKey` in `shared/dynamodb_client.py` or paginate the API.
- **Implementation complexity:** Low (2 hours)
- **How improvement can be measured:** Unit test with a two-page mocked Query: before returns page 1 only, after returns all items.

## F14 — Medium — User text interpolated into prompts; no Guardrails or output validation.

- **Finding:** User text interpolated into prompts; no Guardrails or output validation.
- **Affected component:** ai-analyzer, ai-planner, quiz prompts
- **AWS Well-Architected pillar:** Security (BPs: SEC11-BP02)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Prompt injection can corrupt stored AI metadata or produce unsafe content.
- **Evidence from the repository:** `ai_analyzer/handler.py:88-101`; no guardrail parameters in `converse()` `:133-137`
- **Recommended remediation:** Delimit user fields, validate JSON output schema and ranges, attach a Bedrock guardrail.
- **Implementation complexity:** Medium (2 days)
- **How improvement can be measured:** Red-team set of 10 injection prompts: count producing out-of-schema or policy-violating output, before vs after.

## F15 — Medium — Quotas not documented or monitored.

- **Finding:** Quotas not documented or monitored.
- **Affected component:** Bedrock, Lambda, API Gateway quotas
- **AWS Well-Architected pillar:** Reliability (BPs: REL01-BP01, REL01-BP04)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Throttling at demo time is unexpected.
- **Evidence from the repository:** No quota notes in `README.md` or `.kiro/specs`; no quota alarms in the stack
- **Recommended remediation:** Document quotas; alarm on Bedrock throttles and Lambda `ConcurrentExecutions`.
- **Implementation complexity:** Low (2 hours)
- **How improvement can be measured:** Quota table exists; alarms present in the synthesized template.

## F16 — Medium — No user-experience telemetry.

- **Finding:** No user-experience telemetry.
- **Affected component:** React frontend
- **AWS Well-Architected pillar:** Operational Excellence (BPs: OPS01-BP02, PERF05-BP01)
- **Risk and potential impact:** Impact Moderate, Likelihood Medium. Client errors and slow pages are invisible.
- **Evidence from the repository:** No RUM or error reporting in `frontend/src`
- **Recommended remediation:** CloudWatch RUM app monitor in CDK and the web client in `frontend/src/main.tsx`.
- **Implementation complexity:** Low (half a day)
- **How improvement can be measured:** RUM dashboard shows page loads and JS errors for a test session.

## F17 — Low — No budget, tags or cost model.

- **Finding:** No budget, tags or cost model.
- **Affected component:** Account/stack governance
- **AWS Well-Architected pillar:** Cost Optimization (BPs: COST01-BP01, COST01-BP03, COST02-BP01, COST02-BP02, COST05-BP02, COST06-BP01)
- **Risk and potential impact:** Impact Minor, Likelihood Medium. Unexpected Bedrock or WAF spend is noticed late.
- **Evidence from the repository:** No Budget or Tags in `learningpath_ai_stack.py`
- **Recommended remediation:** `aws_budgets.CfnBudget` with 80% alert; `cdk.Tags.of(app)` tags; one-page cost model.
- **Implementation complexity:** Low (2 hours)
- **How improvement can be measured:** Template resource count with tags: 0% → 100%; budget present.

## F18 — Low — Nightly rule sends no user IDs, so the reset does nothing.

- **Finding:** Nightly rule sends no user IDs, so the reset does nothing.
- **Affected component:** EventBridge rule; progress-tracker
- **AWS Well-Architected pillar:** Sustainability (functional bug) (BPs: SUS02-BP03)
- **Risk and potential impact:** Impact Minor, Likelihood Medium. Streaks never reset; a daily invocation wastes compute.
- **Evidence from the repository:** `learningpath_ai_stack.py:539-551`; `progress_tracker/handler.py:279-295`
- **Recommended remediation:** Compute streak status on read, or query stale users; remove the schedule if unused.
- **Implementation complexity:** Low (2 hours)
- **How improvement can be measured:** Unit test: user with a stale `lastCompletionDate` has streak 0 after the job runs.

## F19 — Low — Memory and architecture never chosen (128 MB, x86_64).

- **Finding:** Memory and architecture never chosen (128 MB, x86_64).
- **Affected component:** All Lambda functions
- **AWS Well-Architected pillar:** Performance / Cost / Sustainability (BPs: PERF02-BP03, COST06-BP02, SUS03-BP04)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** No `memory_size` or `architecture` in `learningpath_ai_stack.py`
- **Recommended remediation:** Power-tune each function; set `Architecture.ARM_64`.
- **Implementation complexity:** Low (half a day)
- **How improvement can be measured:** p95 Duration and cost per 1k invocations from Power Tuning output, before vs after.

## F20 — Low — Generated files tracked; no TTL.

- **Finding:** Generated files tracked; no TTL.
- **Affected component:** Repository; DynamoDB
- **AWS Well-Architected pillar:** Sustainability (BPs: SUS04-BP01, COST03-BP03, PERF03-BP02)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** 6,344 tracked files including `frontend/node_modules`, `frontend/dist`, `.hypothesis`; no TTL in table definition `learningpath_ai_stack.py:218-234`
- **Recommended remediation:** `.gitignore`; untrack generated files; TTL attribute on superseded plans.
- **Implementation complexity:** Low (1 hour)
- **How improvement can be measured:** Tracked file count and repo size before vs after.

## F21 — Low — No runbooks or playbooks.

- **Finding:** No runbooks or playbooks.
- **Affected component:** Operations docs
- **AWS Well-Architected pillar:** Operational Excellence (BPs: OPS05-BP01, OPS05-BP02, REL12-BP01, REL08-BP01, OPS07-BP03)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** No runbooks in the repository
- **Recommended remediation:** `docs/runbooks/` for deploy, rollback, PITR restore, Bedrock throttling.
- **Implementation complexity:** Low (half a day)
- **How improvement can be measured:** Runbooks exist and one restore runbook is exercised once.

## F22 — Low — No SLO, RTO/RPO or latency KPIs with alarms.

- **Finding:** No SLO, RTO/RPO or latency KPIs with alarms.
- **Affected component:** Service objectives
- **AWS Well-Architected pillar:** Reliability / Performance Efficiency (BPs: REL11-BP07, REL13-BP01, REL13-BP02, REL13-BP03, REL13-BP05, PERF01-BP01, PERF01-BP03, PERF01-BP04)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** Targets only as comments `learningpath_ai_stack.py:486,532`
- **Recommended remediation:** Define SLO and RTO/RPO; p95 alarms against the 2 s and 3 s targets.
- **Implementation complexity:** Low to Medium
- **How improvement can be measured:** SLO doc exists; alarms present; monthly SLO attainment reported.

## F23 — Low — No load, resilience or end-to-end performance tests.

- **Finding:** No load, resilience or end-to-end performance tests.
- **Affected component:** Testing
- **AWS Well-Architected pillar:** Reliability / Performance Efficiency (BPs: REL07-BP04, REL12-BP03, REL12-BP04, PERF05-BP02, PERF05-BP03, REL08-BP03)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** `backend/tests` are unit/property; `frontend/e2e` uses mocks (`frontend/e2e/helpers/mock-api.ts`)
- **Recommended remediation:** k6/Artillery test against a test stage; one AWS FIS Lambda fault experiment.
- **Implementation complexity:** Medium
- **How improvement can be measured:** Recorded requests/second at which p95 breaches target; first failing component named.

## F24 — Low — PITR on but backups not isolated; restores untested.

- **Finding:** PITR on but backups not isolated; restores untested.
- **Affected component:** DynamoDB backups
- **AWS Well-Architected pillar:** Reliability (BPs: REL09-BP01, REL09-BP02, REL09-BP04, REL09-BP05)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** `learningpath_ai_stack.py:231` PITR; `:214-216` DESTROY outside production
- **Recommended remediation:** Quarterly PITR restore test; AWS Backup vault lock for production.
- **Implementation complexity:** Medium
- **How improvement can be measured:** Measured restore time (minutes) recorded per drill.

## F25 — Low — No data classification, request models or region/runtime review.

- **Finding:** No data classification, request models or region/runtime review.
- **Affected component:** Data, API contract, platform
- **AWS Well-Architected pillar:** Security / Reliability / Performance (BPs: SEC07-BP01, SEC08-BP01, REL03-BP03, PERF03-BP03, PERF04-BP02, PERF04-BP06, PERF05-BP04)
- **Risk and potential impact:** Impact Minor, Likelihood Medium.
- **Evidence from the repository:** `validate_request_body=False` `learningpath_ai_stack.py:665`; region default `infrastructure/app.py:16`
- **Recommended remediation:** Classify data; JSON-schema request models; record region choice; quarterly runtime review.
- **Implementation complexity:** Low to Medium
- **How improvement can be measured:** Invalid request bodies rejected with 400 at API Gateway (test) before reaching Lambda.

## Prioritized shortlist (implement and demonstrate)

1. **F02** — untrack `.env*` and narrow the Pages upload (tracked-file and secret-scan counts).
2. **F06** — remove duplicate placeholder Lambdas (function count 15 → 8 in `cdk synth`).
3. **F04** — SNS subscription plus API 5XX/latency alarms (alarm email screenshot).
4. **F09** — X-Ray tracing (service map screenshot before/after).
5. **F13** — DynamoDB pagination (unit test fails before, passes after).
6. **F11** — Bedrock client timeouts (504 count and p95 over 20 calls).
7. **F10** — async failure destinations (forced failure lands in DLQ).
8. **F08** — WAF rate rule, logging, CORS restriction (BlockedRequests > 0 under a burst test).
9. **F01** — Cognito authorizer (forged token: 200 before, 401 after). Largest change and the most important.

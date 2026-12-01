# LearningPath AI — Before and After the Well-Architected Quick Wins

Branch `wa-quick-wins`, compared with `main` @ `217629c` (the reviewed baseline).
Findings and best-practice IDs refer to [`baseline-review.md`](baseline-review.md) and [`recommendations.md`](recommendations.md).

**How this was measured.** Everything below was measured locally, without deploying to AWS:

1. `python app.py`, which synthesizes the CDK stack to CloudFormation.
2. A script (`metrics.py`, not committed) that counts the relevant resources in the synthesized template.
3. CDK's built-in template validator.
4. The three test suites (`pytest` for backend and infrastructure, `vitest` for frontend).

The same commands were run on `main` and on the branch, so every "before" and "after" number can be reproduced. Nothing was deployed, so runtime effects such as latency, real alarm emails and X-Ray traces still need confirming after a deploy (see the end of this document).

## Architecture

**Before**, as reviewed:

![Architecture before](diagrams/architecture-before.png)

**After** the fixes:

![Architecture after](diagrams/architecture-after.png)

Key: green means added or strengthened, amber means a risk (in the after diagram, still open), and red dashed means missing. Vector sources are `diagrams/architecture-*.svg`; regenerate them with `python3 diagrams/make_diagrams.py`.

## Measured results

| Measure | Before | After | Finding |
|---|---|---|---|
| Lambda functions in the template | 15 | **8** | F06 |
| Duplicate `FunctionName` warnings from CDK's validator (E3019) | 14 | **0** | F06 |
| Synth with real code bundling | **fails** (`TypeError: Don't know how to convert object to JSON: _LocalLambdaBundler`) | **succeeds**: 8 code assets, each with its handler + `shared/` | F06 / REL08-BP05 |
| Functions with X-Ray active tracing | 0 | **8 of 8** | F09 |
| API stage tracing | off | **on** | F09 |
| API access logging | off | **on** (JSON, 30-day log group) | F08 |
| WAF rules | 1 | **3** (Common, KnownBadInputs, per-IP rate limit) | F08 |
| WAF request logging | off | **on** (`aws-waf-logs-learningpath-ai`) | F08 |
| CORS allowed origin (API preflight and Lambda responses) | `*` | **Amplify app URL only** (override with `-c allowed_origin=...`) | F08 |
| Async invokes with a failure destination | 0 of 3 | **3 of 3** (SQS, max event age 1 h, 2 retries) | F10 |
| CloudWatch alarms | 7 | **10** (+ API 5XX, API p95 latency, async failure queue) | F04 |
| Alarm sensitivity | 1 of 1 datapoint | **3 of 5** datapoints | F04 |
| SNS subscriptions | 0 | **1** (email from the `AlertEmail` deploy parameter) | F04 |
| Bedrock client timeouts | botocore defaults (60 s read timeout, legacy retries) | **sync: 3 s connect / 20 s read / 1 attempt; async: 3 s / 10 s / 2 attempts** | F11 |
| DynamoDB queries beyond the 1 MB page limit | first page only | **all pages** (follows `LastEvaluatedKey`) | F13 |
| Files tracked in git | 6,344 | **131** | F02 / F20 |
| `.env` files tracked | 2 (`.env`, `.env.local` with a dev token) | **0** (only `.env.example`) | F02 |
| GitHub Pages upload | whole repo (`path: '.'`) on every push | **`frontend/dist` only**, manual run, mock API | F02 |
| Automated checks on a PR | 0 | **4 jobs**: backend tests, CDK synth + assertions, frontend tests + build + audit, secret scan; plus Dependabot | F03 / F07 |
| Backend tests | 471 pass, **7 fail** | **480 pass**, 0 fail | — |
| Infrastructure tests | 13 pass | **18 pass** (+5 assertions, one per fix) | — |
| Frontend tests | 27 pass, **3 files fail to load** | 27 pass, 0 files fail | — |
| CloudFormation resources | 119 | 125 | — |

The net +6 comes from: 7 fewer Lambda functions; +3 alarms; +3 async-invoke configurations; +2 log groups (API access, WAF); +1 SQS queue; +1 queue policy (TLS-only); +1 WAF logging configuration; +1 SNS subscription; +1 IAM policy (SQS send permission for the destinations).

## What changed and why it helps

### 1. The stack can actually package and deploy its code (F06, REL08-BP05)
- **Before:** a loop created 7 inline placeholder functions with the same names as the 7 real ones. CloudFormation cannot create two functions with the same name in one account and Region, and CDK's validator flagged all 14 definitions. Separately, the local bundler subclassed `cdk.ILocalBundling`. Python CDK requires `@jsii.implements` for interfaces, so any synth with real code crashed. The real handlers could not be packaged.
- **After:** the placeholder loop is removed and the bundler uses `@jsii.implements(cdk.ILocalBundling)`. A real synth produces 8 code assets with handler code and `shared/`.
- **Effect:** 7 fewer functions to deploy, monitor and pay for, and a template that should deploy cleanly. Dashboards and alarms now point at the functions that run the code.
- **Files:** `infrastructure/learningpath_ai/learningpath_ai_stack.py`.

### 2. Alarms reach a person (F04, OPS06-BP03, REL11-BP06)
- **Before:** 7 alarms published to an SNS topic with no subscribers. A single bad minute was enough to fire them.
- **After:**
  - A required `AlertEmail` deploy parameter adds an email subscription.
  - New alarms cover API 5XX errors, API p95 latency above the 3 s target, and any message in the async failure queue.
  - Every alarm needs 3 of 5 datapoints to fire.
- **Effect:** outages and lost background jobs now produce a notification, with fewer false alarms.
- **Note:** `cdk deploy` now needs `--parameters AlertEmail=you@example.com`.

### 3. Requests can be traced end to end (F09, OPS01-BP04, REL06-BP07)
- **Before:** no tracing anywhere. A failed analysis chain (API → resource-manager → async ai-analyzer → Bedrock) could only be followed by searching logs.
- **After:** X-Ray active tracing on all 8 functions and on the API stage. CDK grants the X-Ray write permissions automatically.
- **Effect:** one service map shows where time goes, including Bedrock call duration, and where a request failed.

### 4. Background failures are kept, not dropped (F10, REL11-BP03, REL05-BP04)
- **Before:** resource-manager, career-goal-manager and progress-tracker invoke ai-analyzer and ai-planner with `InvocationType="Event"`, and EventBridge invokes progress-tracker. After Lambda's default retries over up to 6 hours, a failed event disappeared.
- **After:** all three async targets send failures to `LearningPathAI-AsyncFailures`, an SQS queue with encryption, TLS-only access and 14-day retention. Events older than 1 hour are not retried. The queue has an alarm.
- **Effect:** a lost AI analysis or plan is visible and can be replayed. Capping event age at 1 hour also stops stale retries from repeatedly calling Bedrock.

### 5. Bedrock calls fail fast (F11, REL05-BP05, REL05-BP03)
- **Before:** `boto3.client("bedrock-runtime")` used botocore defaults, which allow up to 60 s per read with legacy retries. The ai-planner Lambda could run 60 s behind an API Gateway integration that times out at 29 s by default.
- **After:** the new module `backend/shared/bedrock_client.py` defines explicit timeouts.
  - **Synchronous API path (ai-planner):** 3 s connect, 20 s read, 1 attempt. The call either finishes or fails inside the 29 s API limit.
  - **Async path (ai-analyzer):** 3 s connect, 10 s read, 2 attempts. Worst case 26 s, inside its 30 s Lambda timeout.
- **Effect:** in the worst case the user gets a clean 503 from the existing error path instead of a gateway 504. A hung model call can no longer keep a Lambda billing for 60 s.
- **Files:** `backend/lambdas/ai_analyzer/handler.py`, `backend/lambdas/ai_planner/handler.py`, `backend/shared/bedrock_client.py`. The analyzer also loses a dead `if False else` expression.

### 6. Lists and search return every item (F13, REL01-BP03, PERF03-BP04)
- **Before:** DynamoDB returns at most 1 MB per `Query`. The search, list, dashboard and planner code read only the first page, so a heavy user's resources were silently cut off.
- **After:** `DynamoDBClient.query()` follows `LastEvaluatedKey` and merges all pages, keeping its existing throttling retries. It returns early when the caller pages explicitly with `Limit` or `ExclusiveStartKey`. Two new unit tests prove both behaviours.
- **Effect:** results are correct at any data size, with no change at any call site. This is a correctness fix more than a speed fix. Very large result sets will eventually need API pagination; that is noted for later.

### 7. Edge protection and request logs (F08, SEC05-BP03, SEC04-BP01, SEC03-BP03)
- **Before:** the WAF had the Common rule set only. There were no WAF or API access logs, and CORS allowed every origin, both in API Gateway and in the hard-coded header in `backend/shared/error_handler.py`.
- **After:**
  - The WAF gains the KnownBadInputs managed rules and a per-IP rate rule (300 requests per 5 minutes).
  - The rate rule starts in COUNT mode, so a classroom behind one NAT isn't blocked by mistake. Deploy with `-c waf_rate_block=true` to enforce it.
  - WAF and API access logs go to 30-day log groups.
  - The allowed origin is the Amplify app URL. The Amplify app is now created first so its URL can be passed to the API and to every Lambda as `ALLOWED_ORIGIN`.
- **Effect:** abusive traffic aimed at the Bedrock-backed routes is counted now and can be blocked with one flag, every request is logged for investigation, and other websites can't call the API from a browser.
- **Note:** access logging needs API Gateway's account-level CloudWatch role. The stack now sets `cloud_watch_role=True` explicitly; the synthesized template already contained that `AWS::ApiGateway::Account` resource before the change, so nothing new is added.

### 8. Secrets and source no longer published (F02, SEC02-BP03, SEC11-BP08)
- **Before:** `frontend/.env` and `frontend/.env.local` (with a dev token) were committed, along with `node_modules`, `dist`, test caches and `__pycache__`. There was no `.gitignore`, and the Pages workflow uploaded the entire repository on every push to `main`.
- **After:**
  - `.gitignore` added, and the files removed from the git index (they stay on disk).
  - The Pages workflow runs only when started by hand and publishes only the Vite build in mock-API mode.
- **Effect:** the repo shrinks from 6,344 to 131 tracked files, and future pushes publish nothing sensitive.
- **Still required (manual):** the old token remains in git history. Treat it as exposed and rotate it. Rewriting history is a separate, destructive decision for you to make.

### 9. Every change is tested before merge (F03 partial, F07, OPS03-BP02, SEC11-BP03)
- **Before:** tests existed but nothing ran them. 7 backend tests had been failing since the code moved to Bedrock's Converse API. Vitest tried to load the Playwright e2e specs, so 3 frontend test files errored.
- **After:**
  - The 7 tests now mock `converse`.
  - Vitest includes `src/**/*.test.{ts,tsx}` only.
  - `.github/workflows/ci.yml` runs on every PR and push: backend tests, `pip-audit`, a real CDK synth, the CDK assertions, frontend tests and build, `npm audit` on production dependencies, and gitleaks.
  - `.github/dependabot.yml` opens weekly update PRs.
  - `infrastructure/tests/test_well_architected_fixes.py` synthesizes the stack in-process and asserts each fix, so a regression fails CI.
- **Effect:** a broken change, a leaked secret or a vulnerable production dependency is caught before merge. Deployment remains manual by design; an OIDC deploy job is the next step.

## Preserved functionality
- No API route, request or response shape, or DynamoDB key changed.
- The only response change is that `Access-Control-Allow-Origin` now carries the configured origin instead of `*`. It still defaults to `*` when `ALLOWED_ORIGIN` is unset, for local runs.
- All 525 tests pass. The infrastructure template test still passes against the refreshed committed template.

## Still open (next phase)
| Finding | Why it was not in this change |
|---|---|
| ~~F01 — authorizer accepts any Bearer token (Critical)~~ | **Fixed and verified live:** Amazon Cognito user pool, managed login with PKCE, Cognito authorizer on every method. Forged tokens get 401 (see Live evidence). |
| F03 — automated deploy and canary rollback | Needs an IAM OIDC role in your AWS account; not created without your approval. |
| F12 idempotency, F14 prompt hardening and Guardrails, F15–F25 | Medium or Low, planned in `recommendations.md`. |
| Dev-tooling advisories (`npm audit`: 2 critical, 4 high in vite/vitest dependencies) | Fixing them means major version upgrades of the build toolchain; Dependabot will raise them as separate PRs. Production dependencies have no high or critical advisory (2 moderate in react-router). |

## Live evidence (deployed to us-east-1, 2026-12-01)

These checks ran against the deployed stack after F01 (Amazon Cognito) was added:

| Check | Result |
|---|---|
| `GET /dashboard` with `Authorization: Bearer anything-at-all` | **401** `{"error":"UNAUTHORIZED","message":"Sign in to continue."}`. The old authorizer returned Allow for any non-empty token |
| `GET /dashboard` with a forged user id as the token / with no header | **401** / **401** |
| Real Cognito user (SRP sign-in) → `GET /dashboard` | **200** |
| `POST /resources` as that user | **201**; `ai-analyzer` then called Amazon Nova Lite asynchronously (about 4 s) and stored `aiMetadata` (priorityScore 95, Intermediate, 1 hour, skills, summary) |
| Second user → `GET /resources` | **200**, and the first user's item is **not visible** (isolation by the verified Cognito `sub`) |
| CORS preflight from `https://evil.example` | `Access-Control-Allow-Origin` is the Amplify URL only (was `*`), so browsers on other sites are refused |
| AWS X-Ray | Traces recorded for `/resources` (about 0.37 s), `/search` (0.46 s) and the 401 responses (0.011 s) |
| Forced async failure (malformed event sent to `ai-analyzer`) | After Lambda's 2 retries, **1 message in `LearningPathAI-AsyncFailures`**. Before, the event was dropped silently |
| SNS alert subscription | Created; **PendingConfirmation** until the owner clicks the AWS confirmation email |
| Frontend | Amplify deployment from the private release bucket: job `SUCCEED`; `/` and `/plan` return 200 |

Three more defects were found and fixed only by deploying, which is why they are not in the offline review:
1. The WAF association raced the API stage, so a fresh deploy failed with "resource doesn't exist". It now targets the stage's own ARN.
2. Amplify had no single-page-app rewrite rule, so deep links returned 404. A rewrite to `/index.html` was added.
3. The account's CDK bootstrap assets bucket had been deleted outside CloudFormation. It was recreated with the bootstrap's own settings.

## Confirming after a deploy (needs your AWS account)
1. Deploy: `cdk deploy --context account=<id> --parameters AlertEmail=<you>`. Confirm the SNS email subscription.
2. Run `aws cloudwatch set-alarm-state --alarm-name LearningPathAI-API-5XX --state-value ALARM --state-reason test` and check an email arrives within 5 minutes.
3. Make one `POST /resources` request, then open the X-Ray trace map. It should show API → resource-manager → ai-analyzer → Bedrock.
4. Temporarily deny `bedrock:InvokeModel` on ai-analyzer and add a resource. One message should appear in `LearningPathAI-AsyncFailures` and its alarm should fire.
5. Send a 400-request burst from one IP. `PerIpRateLimit` should show counted requests in the WAF metrics.

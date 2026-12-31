# Sandbox readiness (increment 1.0 · Sprint 1 · AI Builder)

> Checked on 2026-12-31 from SageMaker Studio (JupyterLab) in **us-east-1**, using the Studio execution role
> `getlabs-fde-sagemaker-exec`. **No access keys are used.** Account IDs are masked as `<acct>`. Every check
> below is **read-only**, except one Converse call and one Titan embedding call (together a fraction of a cent).
> **Nothing was created in the account.**

| | |
|---|---|
| Increment 1.0 acceptance | The repo is created from the template, with a README that lists team roles · a first Converse call from the browser IDE · no keys or secrets in the repo |
| Day 3 Lab 3 done-when | All six checks pass, and any failure is logged with its exact error text for eClerx IT |
| AI Builder scope | The six checks, **plus** the model and service access the recommended option needs (Day 5 Lab 3: "check in the console that the services an option needs are available") |
| **Verdict** | **Ready to build option B, with three open items.** 5 of 6 checks pass. The repo check is partial: 3 of 5 names are missing from the README. The backend can't call Claude 5.x models yet (S1, S2). Create permissions are unverified |

## 1. The six Day 3 checks

| # | Check | How | Result | Evidence |
|---|---|---|---|---|
| 1 | **Login** | Open the team account | ✅ for M3 (Shahnawaz) · ⏳ the other members confirm for themselves | `aws sts get-caller-identity` → `arn:aws:sts::<acct>:assumed-role/getlabs-fde-sagemaker-exec/SageMaker` |
| 2 | **Browser IDE** | Open the code editor and run Python | ✅ | SageMaker Studio JupyterLab. Python 3.13 (system), **3.12.16** (backend venv, as `.python-version` requires), uv 0.13.10, Node 22.23.5, npm 12.2.3, git 2.43.0, AWS CLI 2.43.1 |
| 3 | **Model access** | First Converse call, reading the reply and token counts | ✅ through the backend's own wrapper | `sdc.llm.bedrock.converse` with `SDC_USE_MOCK_LLM=false` → model `us.anthropic.claude-sonnet-4-5-20250929-v1:0`, reply `'ready'`, **14 tokens in, 4 out** |
| 4 | **Repo** | Created from the template; README lists roles | ⚠️ **Partial** | Created from the template (skeleton commit `6f1506d`). Roles table updated with the 2 members confirmed by git history: M2 **ashishgoyal12** (Architect) and M3 **Shahnawaz** (Builder). **M1, M4 and M5 are still `_name_`** |
| 5 | **Secrets** | Search the repo for keys | ✅ None found | `git grep` over all tracked files for AWS access keys (`AKIA`/`ASIA`), `aws_secret_access_key`, private-key blocks, GitHub and Slack tokens and `sk-` keys: **0 hits**. Tracked env files are only `backend/.env.example` and `frontend/.env.example`, which hold placeholders. `.gitignore` covers `.env`, `*.pem`, `*.key`, `credentials*` and `.aws/` |
| 6 | **Coding tool** | Open the assigned AI tool in the IDE | ✅ | Claude Code in Studio. It was used for the data profile and the spike |

**Repo hygiene note (not a secret):** `docs/untitled.chat` (~6 MB) is a committed chat transcript. It contains **no keys or
account IDs**; the only key-like matches are search commands quoted in the text. It does contain a teammate's email address
and grows with every commit. The owner has chosen to keep it for now and will remove it later if it isn't needed.

**CI checks (from the README, run locally):**

| Check | Result |
|---|---|
| Backend `ruff check` | ✅ All checks passed |
| Backend `ruff format --check` | ✅ |
| Backend `pytest` | ✅ 31 passed |
| Frontend `npm run lint` | ✅ |
| Frontend `npm test` | ✅ 9 tests in 3 files |
| Frontend `npm run build` | ✅ |

## 2. Model access (AI Builder)

| Model | Use (cost model) | Through `boto3` directly | Through the backend `converse()` | Note |
|---|---|---|---|---|
| Claude Sonnet 4.5 `us.` | Backend default | ✅ | ✅ | The `.env.example` default |
| Claude Haiku 4.5 `us.` | — | ✅ | ✅ | Spike configuration C |
| **Claude Haiku 5.5 `us.`** | **Base: classify and extract** | ✅ (without `temperature`) | ❌ | **S1:** `ValidationException: ... temperature is deprecated for this model`. **S2:** the reply starts with a `reasoningContent` block, so `content[0]["text"]` raises `KeyError: 'text'` |
| Claude Sonnet 5.5 `us.` | **Base: propose and draft** | Listed `ACTIVE` | ❌ (same as Haiku 5.5, expected) | Not called. Same model family as Haiku 5.5 |
| Amazon Titan Text Embeddings v2 | Knowledge-base embeddings | ✅ `ACTIVE`. One call: 256 dimensions, 7 tokens | n/a | Needed for option A and B's SOP retrieval |

**All Anthropic models the cost model uses are `ACTIVE` as `us.` (Regional) inference profiles**, alongside `global.`
ones. The Regional profiles are the ones that satisfy constraint C4. The backend fix for S1 and S2 is a precondition for
increment 2.1. Details are in [spike Run 2](../03-options/spike-run2-bedrock.md#two-blocking-backend-bugs-found-first-s1-s2).

## 3. Service access for the recommended option (B, on Bedrock Flows)

All calls are read-only `list`/`get` calls in us-east-1. **✅ means the role can read the service.** It does not prove the
role can create in it (see section 4).

| Service | Needed by | Call | Result |
|---|---|---|---|
| Bedrock Flows | B (orchestration) | `bedrock-agent list-flows` | ✅ 0 flows |
| Bedrock Knowledge Bases | A; B's SOP node | `bedrock-agent list-knowledge-bases` | ✅ 0 knowledge bases |
| OpenSearch Serverless | Knowledge-base vector store | `opensearchserverless list-collections` | ✅ 0 collections |
| Bedrock Guardrails | A, B, C | `bedrock list-guardrails` | ✅ 5 existing (other teams' or shared) |
| Lambda | B (trade and SSI lookups, rule compare, act) | `lambda list-functions` | ✅ |
| S3 | SOP corpus, Settlement Core drop folder | `s3api list-buckets` | ✅ 13 buckets |
| Bedrock Agents | C | `bedrock-agent list-agents` | ✅ 5 existing |
| Step Functions | B's alternative | `stepfunctions list-state-machines` | ✅ |
| AgentCore Runtime | C on the LangGraph path | `bedrock-agentcore-control list-agent-runtimes` | ✅ 0 runtimes |
| AWS Budgets | Spend guardrail (Day 4) | `budgets describe-budgets` | ✅ 3 budgets exist |

**Every service options A, B and C need is reachable from the sandbox role.** Nothing found here changes the
feasibility scores in the [options matrix](../03-options/README.md#step-2-scores-for-the-bedrock-designs-15-day-5-anchors).

## 4. Not verified: create permissions

The role **can't inspect its own permissions**:

```
iam:SimulatePrincipalPolicy  -> AccessDenied ... no identity-based policy allows the iam:SimulatePrincipalPolicy action
iam:ListAttachedRolePolicies -> AccessDenied (authorization id bhdn6gng3efa45zoey03xc939)
iam:ListRolePolicies         -> AccessDenied (authorization id dd7mwm8n1h7od1s5lvpzcuxrt)
```

So whether the role may **create** a Flow, a Knowledge Base, an OpenSearch Serverless collection, a Guardrail or a Lambda
function, and **pass a service role** to them (`iam:PassRole`), is unknown. It wasn't tested by creating resources: the
account is shared, and an OpenSearch Serverless collection costs from ~$350 a month (2 OCUs) as soon as it exists.

## Open items

| # | Item | Owner | Blocks |
|---|---|---|---|
| R1 | Add the names for M1, M4 and M5 to the README roles table | Each member | Increment 1.0 sign-off |
| R2 | Each member confirms login and IDE (checks 1 and 2) and shows it to the facilitator | Each member | Increment 1.0 sign-off |
| R3 | Fix S1 (`temperature`) and S2 (reasoning block) in `sdc/llm/bedrock.py`, and set `thinking` per step | AI Builder | Increment 2.1 on Claude 5.x |
| R4 | Ask eClerx IT or the facilitator which **create** actions the role has: `bedrock:CreateFlow`, `bedrock:CreateKnowledgeBase`, `aoss:CreateCollection`, `bedrock:CreateGuardrail`, `lambda:CreateFunction`, `iam:PassRole`. Or create one free resource (an empty Flow) as a test, with team agreement | AI Builder with Platform and DevOps | Sprint 2 build of option B |
| R5 | Agree who creates the shared OpenSearch Serverless collection, and when. It is the biggest fixed cost ($350 a month) | Platform and DevOps | Knowledge-base infra, cost alarms |

## Reproduce

From a Studio terminal (read-only, except the two model calls):

```bash
aws sts get-caller-identity --query Arn --output text
aws bedrock-agent list-flows --region us-east-1 --max-results 5
aws bedrock-agent list-knowledge-bases --region us-east-1 --max-results 5
aws opensearchserverless list-collections --region us-east-1
aws bedrock list-guardrails --region us-east-1 --max-results 5
cd backend && SDC_USE_MOCK_LLM=false uv run python -c \
  "from sdc.llm.bedrock import converse; r=converse('Reply with the single word: ready'); print(r)"
```

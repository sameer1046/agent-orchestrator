# AgentOps AI — Agentic Incident Intelligence

An intermediate, runnable portfolio project demonstrating FastAPI, Pydantic, LangGraph orchestration, retrieval-augmented incident analysis, testing, Docker, and an AWS deployment path.

> This is a demonstrator using synthetic incident data and deterministic analysis. It does not connect to real infrastructure, and must not be used to make production changes.

## Features
- REST API with Pydantic request/response validation.
- LangGraph workflow with four sequential specialist nodes: log analysis, historical retrieval, root-cause hypothesis, and remediation recommendations.
- Local searchable incident knowledge base (lexical baseline, deliberately dependency-light).
- Confidence score and explicit human-approval requirement.
- Pytest API tests and Docker packaging.

## Architecture
Client → FastAPI/Pydantic → LangGraph → (Log Analysis → Retrieval → Diagnosis → Recommendations) → Incident report.

The current retrieval implementation is lexical search over `data/incidents.json`. For a production-style extension, replace `KnowledgeBase.search()` with embedding generation and FAISS or an AWS-managed vector store, store source metadata, and return citations for every retrieved chunk.

## Run locally
Python 3.11 is recommended.

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs

## Example request
```bash
curl -X POST http://localhost:8000/incidents/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Payment API database timeouts",
    "service": "payments-api",
    "severity": "high",
    "description": "Requests fail with HTTP 500 and database connection pool exhausted",
    "logs": "ERROR db timeout: too many connections; connection pool exhausted"
  }'
```

Expected behavior: the report identifies a database connection-pool signal, retrieves a related synthetic incident, proposes a hypothesis, and returns reviewable actions. Confidence is a heuristic, not a calibrated probability.

## Run tests
```bash
pytest -q
```

## Run with Docker
```bash
docker compose up --build
```
Then visit http://localhost:8000/docs.

## AWS deployment path
Recommended intermediate path: **ECR + ECS Fargate + Application Load Balancer + CloudWatch**. This avoids operating a Kubernetes control plane before the application needs it.

1. Create an ECR repository and push the Docker image.
2. Create an ECS cluster and Fargate task definition (1 vCPU / 2 GB is a starting point, not a sizing guarantee).
3. Put tasks in private subnets; expose only the ALB.
4. Configure an ALB health check on `/health`.
5. Store secrets in AWS Secrets Manager; attach an IAM task role with least privilege.
6. Send application logs to CloudWatch; configure alarms for 5xx rate, task restarts, and latency.
7. Use Terraform or CloudFormation to make infrastructure reproducible.
8. Add authentication (for example, an enterprise identity provider), TLS, WAF, rate limiting, encryption, and audit retention before any real deployment.

Do not place AWS credentials or API keys in the image, source code, or `.env` committed to Git.

## Evaluation plan
Create a labeled set of representative incidents and score:
- Retrieval: Precision@k, Recall@k, MRR.
- Diagnosis: top-1 root-cause accuracy against reviewer labels.
- Grounding: percentage of claims supported by retrieved evidence.
- Safety: unsafe-action rate and human-approval compliance.
- Operations: p50/p95 latency, error rate, and cost per analysis.

Use RAGAS or DeepEval when an LLM-backed RAG implementation is added. Establish a baseline and compare changes on a held-out test set. Do not treat an LLM judge as ground truth.

## Next engineering increments
1. Replace lexical retrieval with Sentence Transformers embeddings + FAISS.
2. Add an LLM provider adapter and structured output; retain deterministic fallback.
3. Add source chunk IDs and evidence citations.
4. Add human approval endpoint and immutable audit events.
5. Add authentication, authorization, redaction, and rate limits.
6. Add MCP tools with allowlists and read-only defaults.
7. Add CI pipeline, IaC, CloudWatch dashboards, and load tests.

## Interview explanation
"I built an Agentic AI incident-intelligence prototype using Python, FastAPI, Pydantic, and LangGraph. The graph coordinates specialist steps for log-signal extraction, retrieval of similar historical incidents, root-cause hypothesis generation, and remediation recommendations. The API returns structured output with evidence, a heuristic confidence indicator, and an explicit human-approval requirement. I added API tests and Docker packaging, and documented an AWS ECS deployment path. I designed it so retrieval, model providers, and infrastructure integrations can be upgraded independently."

Be precise in interviews: this starter uses deterministic rule-based analysis and lexical retrieval. Describe embeddings, LLMs, MCP, A2A, AWS deployment, or production metrics as planned extensions unless you actually implement and test them.

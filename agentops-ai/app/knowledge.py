"""Small local knowledge base; replace with S3 + managed vector search for production."""
import json
from pathlib import Path
from typing import Any

SEED = [
    {"id":"INC-1001","title":"Database connection pool exhausted","service":"payments-api",
     "symptoms":"HTTP 500 timeout database connection pool exhausted too many connections",
     "resolution":"Inspect connection leaks, tune pool size against database limits, and ensure connections are returned in finally blocks."},
    {"id":"INC-1002","title":"High latency after deployment","service":"customer-api",
     "symptoms":"p95 latency increased after release slow requests CPU saturation",
     "resolution":"Compare release metrics, inspect hot paths, scale only after checking CPU throttling, and roll back if SLOs remain breached."},
    {"id":"INC-1003","title":"Redis cache unavailable","service":"catalog-api",
     "symptoms":"redis connection refused cache unavailable timeout",
     "resolution":"Check Redis health and network policy, verify endpoint and credentials, and use a bounded fallback with circuit breaker."},
    {"id":"INC-1004","title":"Kubernetes pods restarting","service":"orders-api",
     "symptoms":"CrashLoopBackOff OOMKilled memory limit container restarted",
     "resolution":"Inspect previous container logs and memory usage, profile memory growth, then right-size limits based on measured demand."},
    {"id":"INC-1005","title":"Upstream dependency timeout","service":"checkout-api",
     "symptoms":"upstream timeout 504 gateway timeout downstream dependency",
     "resolution":"Check dependency health, enforce connection and request timeouts, add bounded retries with jitter, and use a circuit breaker."}
]

class KnowledgeBase:
    def __init__(self, data_dir: str = "data"):
        self.path = Path(data_dir) / "incidents.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text(json.dumps(SEED, indent=2))

    def all(self) -> list[dict[str, Any]]:
        return json.loads(self.path.read_text())

    def search(self, query: str, limit: int = 3) -> list[dict[str, Any]]:
        # Lightweight lexical retrieval keeps local setup dependency-free.
        # Upgrade path: sentence-transformers embeddings + FAISS index.
        terms = {t.lower() for t in query.split() if len(t) > 2}
        scored = []
        for item in self.all():
            corpus = " ".join([item["title"], item["service"], item["symptoms"], item["resolution"]]).lower()
            score = sum(1 for term in terms if term in corpus) / max(len(terms), 1)
            if score > 0:
                scored.append((score, item))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{"score": round(s, 3), **item} for s, item in scored[:limit]]

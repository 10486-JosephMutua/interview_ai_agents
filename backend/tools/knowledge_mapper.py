from typing import Dict, Optional
from utils.logger import get_logger

logger = get_logger("nexus.knowledge_mapper")

KEYWORD_MAP = {
    "React": ["react", "jsx", "hook", "useeffect", "usestate", "component", "virtual dom", "reconciliation"],
    "TypeScript": ["typescript", "ts", "type", "interface", "generic", "narrowing", "infer"],
    "Python": ["python", "async", "asyncio", "decorator", "generator", "pep", "gil"],
    "FastAPI": ["fastapi", "pydantic", "depends", "middleware", "endpoint"],
    "PostgreSQL": ["postgres", "sql", "query", "index", "join", "transaction", "acid", "explain"],
    "Redis": ["redis", "cache", "ttl", "eviction", "pub/sub", "sorted set"],
    "Kubernetes": ["kubernetes", "k8s", "pod", "deployment", "ingress", "hpa", "rbac", "namespace"],
    "Terraform": ["terraform", "iac", "state", "module", "provider", "plan", "apply"],
    "PyTorch": ["pytorch", "tensor", "gradient", "autograd", "loss", "optimizer", "cuda"],
    "Machine Learning": ["model", "training", "overfitting", "regularization", "bias", "variance"],
    "LLM": ["llm", "transformer", "attention", "fine-tuning", "rag", "embedding", "prompt"],
    "System Design": ["scalability", "distributed", "microservice", "load balancer", "cap theorem"],
    "Testing": ["test", "unit", "integration", "mock", "fixture", "coverage", "tdd"],
    "Docker": ["docker", "container", "image", "dockerfile", "layer", "registry"],
    "CI/CD": ["ci/cd", "pipeline", "github actions", "argocd", "gitops", "deploy"],
    "Networking": ["tcp", "http", "dns", "tls", "ssl", "network", "latency", "bandwidth"],
    "Security": ["auth", "oauth", "jwt", "rbac", "xss", "injection", "zero trust"],
    "Algorithms": ["algorithm", "complexity", "big o", "sort", "search", "recursion", "dp"],
    "Data Structures": ["array", "linked list", "tree", "graph", "hash", "heap", "queue"],
    "MLOps": ["mlops", "mlflow", "experiment", "model registry", "serving", "monitoring"],
}


class KnowledgeMapper:
    def __init__(self, focus_areas: list):
        self.focus_areas = focus_areas
        logger.debug(f"[KnowledgeMapper] Initialized with {len(focus_areas)} focus areas")

    def classify(self, text: str) -> Optional[str]:
        lower = text.lower()
        best_match, best_count = None, 0
        for area in self.focus_areas:
            # Direct match
            if area.lower() in lower:
                return area
            # Keyword match
            kws = KEYWORD_MAP.get(area, [])
            count = sum(1 for kw in kws if kw in lower)
            if count > best_count:
                best_count = count
                best_match = area
        return best_match if best_count > 0 else (self.focus_areas[0] if self.focus_areas else None)

    def get_radar_data(self, topic_scores: Dict[str, float]) -> dict:
        radar = [
            {"topic": area, "score": round(topic_scores.get(area, 0) * 10), "max": 100}
            for area in self.focus_areas
        ]
        return {"radar": radar, "topics": self.focus_areas}

    def coverage_pct(self, topic_scores: Dict) -> float:
        covered = sum(1 for a in self.focus_areas if a in topic_scores)
        return round(covered / max(len(self.focus_areas), 1) * 100, 1)

"""
NexusInterview — Job Listings Store
-------------------------------------
Simulates LinkedIn-style job descriptions that companies upload.
Every candidate for a given job_id is evaluated against the SAME requirements.

In production: persist to a database and expose a POST /api/jobs endpoint
for companies to upload their JDs via the UI.
"""

from typing import Optional
from utils.logger import get_logger

logger = get_logger("nexus.jobs")

# ── Mock Job Database ─────────────────────────────────────────────────────────
# Format mirrors what a recruiter would paste from LinkedIn / upload via UI.

JOB_LISTINGS: dict = {
    "job_001": {
        "job_id": "job_001",
        "company": "TechVision AI",
        "title": "Senior Frontend Engineer",
        "location": "Remote / Nairobi",
        "type": "Full-Time",
        "posted": "2024-12-01",
        "about_company": (
            "TechVision AI builds next-generation AI-powered SaaS products "
            "for enterprise customers across East Africa and Europe."
        ),
        "role_summary": (
            "We are looking for a Senior Frontend Engineer to lead our consumer-facing "
            "dashboard team. You will own the React architecture, mentor two junior engineers, "
            "and collaborate directly with our product and design teams."
        ),
        "responsibilities": [
            "Architect and build scalable React applications with TypeScript",
            "Define and enforce frontend code standards, testing patterns, and CI/CD pipelines",
            "Collaborate with backend engineers on API contracts",
            "Lead performance optimization initiatives (Core Web Vitals, bundle analysis)",
            "Conduct code reviews and mentor junior developers",
            "Work closely with UI/UX designers to implement pixel-perfect interfaces",
        ],
        "required_qualifications": [
            "5+ years of experience in frontend engineering",
            "Expert-level React (hooks, context, performance patterns, concurrent features)",
            "TypeScript — you write typed code by default",
            "State management (Redux Toolkit, Zustand, or Jotai)",
            "CSS-in-JS, Tailwind CSS, or equivalent styling systems",
            "Testing: Jest, React Testing Library, Playwright/Cypress",
            "Performance: Web Vitals, lazy loading, code splitting",
            "Git, code review practices, and collaborative development",
        ],
        "preferred_qualifications": [
            "Experience with Next.js or Remix",
            "GraphQL and Apollo Client",
            "Micro-frontend architecture",
            "Design systems experience (Storybook, Figma tokens)",
            "Open-source contributions",
        ],
        "tech_stack": ["React", "TypeScript", "Next.js", "Tailwind CSS", "GraphQL", "Jest", "Playwright", "Vercel"],
        "seniority": "senior",
        "team_size": "8 engineers",
        "interview_focus_areas": [
            "React internals and performance",
            "TypeScript type system depth",
            "Testing strategies",
            "System design for frontend",
            "Leadership and code review approach",
            "Browser APIs and web platform",
        ],
        "deal_breakers": [
            "No TypeScript experience",
            "Cannot explain React rendering lifecycle",
            "No experience with testing",
        ],
        "compensation": "$80,000–$110,000 / year",
    },

    "job_002": {
        "job_id": "job_002",
        "company": "DataFlow Systems",
        "title": "Backend Engineer (Python / FastAPI)",
        "location": "Hybrid — Nairobi",
        "type": "Full-Time",
        "posted": "2024-12-05",
        "about_company": (
            "DataFlow Systems builds real-time data pipelines and analytics infrastructure "
            "for financial services clients in Sub-Saharan Africa."
        ),
        "role_summary": (
            "Join our backend engineering team to build high-throughput APIs, "
            "data ingestion pipelines, and internal tooling that processes millions "
            "of financial transactions per day."
        ),
        "responsibilities": [
            "Design and implement RESTful and event-driven APIs using FastAPI",
            "Build and maintain data pipelines using Kafka and Celery",
            "Write efficient SQL and NoSQL queries (PostgreSQL, Redis, MongoDB)",
            "Ensure system reliability via observability, alerting, and on-call rotation",
            "Participate in architecture decisions and technical planning",
            "Write comprehensive unit and integration tests",
        ],
        "required_qualifications": [
            "3+ years Python backend engineering",
            "FastAPI or Flask at production scale",
            "PostgreSQL — query optimization, indexing, transactions",
            "Redis — caching strategies, pub/sub",
            "Async Python (asyncio, concurrent programming)",
            "Docker and containerized deployments",
            "Testing: pytest, fixtures, mocking",
            "Understanding of CAP theorem and distributed systems basics",
        ],
        "preferred_qualifications": [
            "Kafka or RabbitMQ experience",
            "Kubernetes / AWS ECS deployment",
            "Celery for task queues",
            "Financial data handling or PCI-DSS awareness",
            "Experience with time-series databases (InfluxDB, TimescaleDB)",
        ],
        "tech_stack": ["Python", "FastAPI", "PostgreSQL", "Redis", "Kafka", "Docker", "Celery", "AWS"],
        "seniority": "mid",
        "team_size": "12 engineers",
        "interview_focus_areas": [
            "Python internals and async patterns",
            "API design and REST best practices",
            "Database design and query optimization",
            "System design for high-throughput services",
            "Caching and messaging patterns",
            "Testing and reliability engineering",
        ],
        "deal_breakers": [
            "No async Python experience",
            "Cannot design a normalized database schema",
            "No Docker knowledge",
        ],
        "compensation": "$55,000–$80,000 / year",
    },

    "job_003": {
        "job_id": "job_003",
        "company": "Luminary Labs",
        "title": "ML Engineer",
        "location": "Remote",
        "type": "Full-Time",
        "posted": "2024-12-10",
        "about_company": (
            "Luminary Labs builds AI-first products including an LLM-powered document "
            "processing platform and computer vision tools for agriculture in Africa."
        ),
        "role_summary": (
            "We need an ML Engineer who can take models from research into production. "
            "You will work on fine-tuning LLMs, building inference pipelines, "
            "and deploying models to our cloud infrastructure."
        ),
        "responsibilities": [
            "Fine-tune and evaluate large language models (LLaMA, Mistral, Gemma)",
            "Build inference pipelines using FastAPI + Triton or vLLM",
            "Implement RAG systems with vector databases (Pinecone, Chroma)",
            "Design MLOps pipelines: training, evaluation, deployment, monitoring",
            "Collaborate with data engineers on feature pipelines",
            "Write model evaluation frameworks and track experiments with MLflow",
        ],
        "required_qualifications": [
            "3+ years in ML engineering (not just data science)",
            "PyTorch — training loops, custom datasets, distributed training basics",
            "Experience fine-tuning transformers (HuggingFace ecosystem)",
            "Vector databases and embedding-based retrieval (RAG)",
            "Model serving: ONNX, vLLM, Triton, or TorchServe",
            "Python, NumPy, pandas proficiency",
            "MLOps: experiment tracking, model versioning, A/B testing",
            "Docker and cloud deployment (AWS SageMaker, GCP Vertex AI, or equivalent)",
        ],
        "preferred_qualifications": [
            "LangChain / LlamaIndex for LLM application development",
            "RLHF or DPO fine-tuning experience",
            "Computer vision (YOLO, CLIP, SAM)",
            "Quantization techniques (GPTQ, GGUF, AWQ)",
            "Kubernetes and GPU cluster management",
        ],
        "tech_stack": ["Python", "PyTorch", "HuggingFace", "LangChain", "Pinecone", "MLflow", "Docker", "AWS"],
        "seniority": "mid-senior",
        "team_size": "6 engineers",
        "interview_focus_areas": [
            "LLM fine-tuning and evaluation",
            "RAG architecture and retrieval strategies",
            "MLOps and model deployment",
            "PyTorch and deep learning fundamentals",
            "System design for ML systems",
            "Statistical evaluation and metrics",
        ],
        "deal_breakers": [
            "No production ML deployment experience",
            "Cannot explain transformer attention mechanism",
            "No MLOps or experiment tracking knowledge",
        ],
        "compensation": "$85,000–$120,000 / year",
    },

    "job_004": {
        "job_id": "job_004",
        "company": "InfraNest",
        "title": "DevOps / Platform Engineer",
        "location": "Remote",
        "type": "Full-Time",
        "posted": "2024-12-08",
        "about_company": (
            "InfraNest provides managed cloud infrastructure and DevOps consulting "
            "to fast-growing startups across Africa."
        ),
        "role_summary": (
            "We need a DevOps Engineer to own our platform engineering practice — "
            "CI/CD, Kubernetes clusters, Terraform modules, and SRE practices."
        ),
        "responsibilities": [
            "Design and maintain CI/CD pipelines (GitHub Actions, ArgoCD)",
            "Manage multi-environment Kubernetes clusters (EKS/GKE)",
            "Write Terraform modules for infrastructure provisioning",
            "Implement observability stack: Prometheus, Grafana, Loki, Alertmanager",
            "Drive SLO/SLI definitions and on-call processes",
            "Harden infrastructure security and implement RBAC policies",
        ],
        "required_qualifications": [
            "3+ years in DevOps/Platform/SRE roles",
            "Kubernetes — deployments, services, ingress, RBAC, HPA",
            "Terraform — modules, state management, remote backends",
            "CI/CD — GitHub Actions, Jenkins, or GitLab CI",
            "Linux systems administration and shell scripting",
            "Monitoring and alerting (Prometheus + Grafana)",
            "Container fundamentals: Docker, image optimization, registries",
            "Cloud: AWS or GCP (at least one in depth)",
        ],
        "preferred_qualifications": [
            "ArgoCD or Flux for GitOps",
            "Service mesh (Istio or Linkerd)",
            "Vault for secrets management",
            "Multi-cloud experience",
            "Security scanning tools (Trivy, Snyk, Checkov)",
        ],
        "tech_stack": ["Kubernetes", "Terraform", "AWS", "GitHub Actions", "Prometheus", "Grafana", "Docker", "ArgoCD"],
        "seniority": "mid",
        "team_size": "5 engineers",
        "interview_focus_areas": [
            "Kubernetes architecture and troubleshooting",
            "Terraform IaC patterns",
            "CI/CD pipeline design",
            "Observability and SRE practices",
            "Networking and security in cloud environments",
            "Incident response and post-mortems",
        ],
        "deal_breakers": [
            "No Kubernetes experience",
            "No IaC (Terraform/Pulumi/CDK) knowledge",
            "Cannot explain CI/CD pipeline from commit to production",
        ],
        "compensation": "$65,000–$90,000 / year",
    },
    "job_005": {
        "job_id": "job_005",
        "company": "Light",
        "title": "AI Engineer (Full Stack)",
        "location": "Remote",
        "type": "Full-Time",
        "posted": "2024-12-15",
        "about_company": (
            "Light exists to replace factory-era ERPs with software that feels alive. "
            "Our Smart Financial Platform gives modern, global companies superpowers—"
            "automated accounting, real-time reporting, and financial flows that move "
            "at the speed of the business."
        ),
        "role_summary": (
            "We're looking for builders who can take a customer problem from idea to production. "
            "At Light, AI writes code and the bottleneck has shifted from writing to thinking. "
            "We want AI-native engineers who work end-to-end across our Kotlin/React stack "
            "and ship features built on top of LLMs."
        ),
        "responsibilities": [
            "Take customer problems from idea to production, working end-to-end.",
            "Develop products and features on top of large language models (LLMs).",
            "Work across the stack using Kotlin on the backend and React on the frontend.",
            "Iterate rapidly, shipping early and often in small batches.",
            "Maintain high product standards, ensuring software doesn't just work, but feels good to use.",
            "Leverage AI tooling natively to accelerate development without losing ownership."
        ],
        "required_qualifications": [
            "2-6 years of software engineering experience.",
            "Hands-on experience building products or features on top of LLMs in production.",
            "AI-native workflow (you have fundamentally changed how you work using AI tooling).",
            "Comfortable across the stack (Kotlin and React) — no rigid frontend/backend lanes.",
            "Track record of shipping real, working software to real users (not just demos or prototypes).",
            "Strong product sense and a deep care for the end-user experience."
        ],
        "preferred_qualifications": [
            "Experience building and deploying AI Agents.",
            "Background in fintech or high-stakes systems where data integrity is non-negotiable.",
            "Familiarity with accounting concepts (debits, credits, reconciliation).",
            "Experience in high-growth, ambiguous startup environments.",
        ],
        "tech_stack": ["Kotlin", "React", "LLMs", "AWS", "Terraform", "AI Agents"],
        "seniority": "mid",
        "team_size": "Early Team",
        "interview_focus_areas": [
            "LLM production behavior and limitations",
            "Full-stack problem solving",
            "Product sense and UI/UX intuition",
            "AI-native coding approach",
            "Systems thinking and data integrity"
        ],
        "deal_breakers": [
            "No production experience with LLMs",
            "Refuses to work across the stack (won't touch frontend or backend)",
            "Only builds demos/prototypes; lacks real production software experience"
        ],
        "compensation": "Competitive Salary + Stock Options",
    },
}


# ── Public API ─────────────────────────────────────────────────────────────────

def get_all_jobs() -> list:
    """Return summary list for UI display."""
    return [
        {
            "job_id": j["job_id"],
            "company": j["company"],
            "title": j["title"],
            "location": j["location"],
            "type": j["type"],
            "seniority": j["seniority"],
            "tech_stack": j["tech_stack"][:5],
            "compensation": j.get("compensation", ""),
        }
        for j in JOB_LISTINGS.values()
    ]


def get_job(job_id: str) -> Optional[dict]:
    job = JOB_LISTINGS.get(job_id)
    if not job:
        logger.warning(f"[Jobs] Job not found: {job_id}")
    return job


def add_job(job_data: dict) -> dict:
    """
    Add a new job (company upload via UI).
    Validates required fields before saving.
    """
    required = ["title", "company", "role_summary", "required_qualifications", "interview_focus_areas"]
    for field in required:
        if field not in job_data:
            raise ValueError(f"Missing required field: {field}")

    import uuid
    job_id = f"job_{uuid.uuid4().hex[:6]}"
    job_data["job_id"] = job_id
    JOB_LISTINGS[job_id] = job_data
    logger.info(f"[Jobs] New job added: {job_id} — {job_data['title']} @ {job_data['company']}")
    return job_data


def format_jd_for_prompt(job: dict) -> str:
    """
    Render a job listing as a concise prompt-ready string for the interview agent.
    This is injected into every LLM call so the agent knows what to test for.
    """
    reqs = "\n".join(f"  - {r}" for r in job.get("required_qualifications", []))
    prefs = "\n".join(f"  - {p}" for p in job.get("preferred_qualifications", []))
    focus = "\n".join(f"  - {f}" for f in job.get("interview_focus_areas", []))
    breakers = "\n".join(f"  - {b}" for b in job.get("deal_breakers", []))

    return f"""
=== JOB: {job['title']} @ {job['company']} ===
Seniority: {job.get('seniority', 'not specified')}
Role Summary: {job.get('role_summary', '')}

REQUIRED QUALIFICATIONS:
{reqs}

PREFERRED QUALIFICATIONS:
{prefs}

FOCUS AREAS FOR THIS INTERVIEW:
{focus}

DEAL BREAKERS (auto-flag if candidate fails these):
{breakers}

Tech Stack: {', '.join(job.get('tech_stack', []))}
""".strip()

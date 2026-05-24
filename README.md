# 🔄 GitOps CI/CD Pipeline

> **End-to-end automated delivery pipeline** — GitHub Actions builds and pushes Docker images to ECR, ArgoCD detects the change and deploys to Kubernetes. Zero manual steps from code to production.

[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![ArgoCD](https://img.shields.io/badge/ArgoCD-EF7B4D?style=flat-square&logo=argo&logoColor=white)](https://argo-cd.readthedocs.io)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

---

## 🎯 Problem Statement

Teams waste hours on manual deployments — building Docker images locally, pushing to registries by hand, and SSHing into servers to restart services. This is error-prone, unauditable, and doesn't scale.

This project implements a **fully automated GitOps pipeline** where:
- Every merged PR triggers an automated build, test, and deploy
- The cluster's desired state lives in Git — not in someone's head
- Any manual change to the cluster is automatically reverted
- Every deployment is traceable to a specific git commit

---

## 🏗️ Architecture

```
Developer                CI (GitHub Actions)              GitOps (ArgoCD)
─────────                ──────────────────               ───────────────
    │                           │                                │
    │  git push to main         │                                │
    ├──────────────────────────►│                                │
    │                           │  1. Run tests                  │
    │                           │  2. Build Docker image         │
    │                           │  3. Push to ECR (git SHA tag)  │
    │                           │  4. Update image tag in repo   │
    │                           │  5. Slack notification         │
    │                           │                                │
    │                           │   git push (tag update)        │
    │                           ├───────────────────────────────►│
    │                           │                                │  sync to cluster
    │                           │                                ├──────────────►
    │                           │                                │   Kubernetes
    │                           │                                │◄──────────────
    │                           │                                │  health check
    │◄───────────────────────────────────────────────────────────┤
    │         Slack: ✅ Deploy successful                         │
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Source Control | GitHub | Code + GitOps config in one place |
| CI | GitHub Actions + OIDC | Secure, keyless AWS authentication |
| Registry | Amazon ECR | Private Docker image storage |
| GitOps | ArgoCD | Declarative, self-healing deployments |
| Config Management | Kustomize | Environment-specific overlays |
| Runtime | Kubernetes (EKS) | Container orchestration |
| Notifications | Slack | Deploy success/failure alerts |

---

## 📁 Project Structure

```
gitops-pipeline/
├── app/                        # Sample Python application
│   ├── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── tests/
│       └── test_main.py
├── k8s/
│   ├── base/                   # Base Kubernetes manifests
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   └── kustomization.yaml
│   └── overlays/
│       ├── dev/                # Dev-specific overrides
│       │   └── kustomization.yaml
│       └── prod/               # Prod-specific overrides
│           └── kustomization.yaml
├── argocd/
│   ├── app-dev.yaml            # ArgoCD Application for dev
│   └── app-prod.yaml           # ArgoCD Application for prod
├── .github/
│   └── workflows/
│       ├── ci.yml              # Test → Build → Push → Update tag
│       └── pr-checks.yml       # Lint and test on every PR
└── docs/
    └── pipeline-guide.md
```

---

## 🚀 Getting Started

### Prerequisites
```bash
kubectl >= 1.29
argocd-cli >= 2.10
docker >= 24
aws-cli >= 2.15
```

### 1. Bootstrap ArgoCD
```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Apply the Application manifests
kubectl apply -f argocd/app-dev.yaml
kubectl apply -f argocd/app-prod.yaml
```

### 2. Configure GitHub Secrets
```
AWS_ROLE_ARN          — IAM role for OIDC (no static keys!)
SLACK_BOT_TOKEN       — Slack bot token
SLACK_CHANNEL_ID      — Channel for deploy notifications
GITOPS_PAT            — GitHub PAT to push tag updates
```

### 3. Trigger your first deploy
```bash
# Make any change and push to main
git commit -m "feat: trigger first deploy" --allow-empty
git push origin main

# Watch ArgoCD sync
argocd app get gitops-pipeline-dev
```

---

## 🔄 Pipeline Flow

### On Pull Request
```
PR opened → lint → unit tests → docker build (no push) → PR comment with results
```

### On Merge to Main
```
Push to main → tests → docker build → push to ECR → 
update image tag in k8s/overlays → ArgoCD detects diff → 
sync to dev → health check → Slack notification
```

### Promotion to Prod
```
Manual approval in GitHub → update prod overlay tag → 
ArgoCD syncs prod → health check → Slack notification
```

---

## 💡 Key Design Decisions

**Why Kustomize over Helm for this pipeline?**
Kustomize overlays are simpler for managing per-environment differences (replica count, resource limits, image tags) without the templating overhead of Helm. For a single app with 2 environments, Kustomize is the right tool.

**Why OIDC instead of AWS access keys?**
Static AWS credentials in GitHub Secrets are a security risk — they never expire and are hard to rotate. OIDC lets GitHub Actions assume an IAM role using a short-lived token. No keys to leak, no keys to rotate.

**Why tag images with git SHA?**
Mutable tags like `latest` hide which code is actually running. A git SHA tag means you can always trace a running container back to an exact commit — essential for debugging and compliance.

**Why ArgoCD self-heal?**
Without self-heal, a `kubectl` command run manually in an emergency stays in place permanently and causes drift. Self-heal ensures Git is always the source of truth — manual changes are reverted within minutes.

---

## 📚 What I Learned

1. **OIDC trust policy must match exactly** — the `sub` condition `repo:org/repo:ref:refs/heads/main` must match your exact branch. A typo silently fails authentication.

2. **Kustomize `images` transformer** is the cleanest way to update image tags — it finds all references to an image across all manifests and updates them atomically.

3. **ArgoCD sync waves** let you control deployment order — run database migrations (wave 1) before the app (wave 2) without writing custom scripts.

4. **GitHub Actions `environment` protection rules** add a manual approval gate before prod deploys — free, built-in, and visible in the Actions UI.

---

## 🗺️ Roadmap

- [ ] Add Canary deployments using Argo Rollouts
- [ ] Implement automated smoke tests post-deploy
- [ ] Add SAST scanning with Trivy in CI
- [ ] Multi-cluster promotion (dev → staging → prod)

---

## 📄 License

MIT

# 2-Tier Application on Kubernetes

A simple 2-tier web application deployed on Kubernetes with NGINX Ingress and Persistent Volume storage.

---

## Project Structure
```
2-tier-application/
├── frontend/
│   ├── index.html         # Simple UI with text input
│   └── Dockerfile         # Nginx container
├── backend/
│   ├── server.js          # Node.js API server
│   ├── package.json       # Dependencies
│   └── Dockerfile         # Node.js container
├── k8s/
│   ├── namespace.yaml     # Kubernetes namespace
│   ├── mongodb-pv.yaml    # Persistent Volume & PVC
│   ├── mongodb.yaml       # MongoDB deployment & service
│   ├── backend.yaml       # Backend deployment & service
│   ├── frontend.yaml      # Frontend deployment & service
│   └── ingress.yaml       # NGINX Ingress rules
├── scripts/
│   ├── deploy.py          # Automated deployment (K8s API)
│   └── requirements.txt   # Python dependencies
├── docs/
│   ├── SETUP_GUIDE.md     # Step-by-step setup on AlmaLinux
│   └── SCALING_GUIDE.md   # How to scale for large deployments
└── README.md              # This file
```

---

## Features
- ✅ Add text via input box
- ✅ Store text in MongoDB database
- ✅ Display all saved texts
- ✅ NGINX Ingress for routing
- ✅ Persistent Volume for database storage
- ✅ Automated deployment via Kubernetes Python API

---

## Architecture

```
                    ┌─────────────────────────────────────┐
                    │         Kubernetes Cluster          │
                    │                                     │
   User ──────────▶ │  ┌─────────────────────────────┐   │
                    │  │     NGINX Ingress           │   │
                    │  │   /     →  frontend:80      │   │
                    │  │   /api  →  backend:3000     │   │
                    │  └─────────────────────────────┘   │
                    │          │            │            │
                    │          ▼            ▼            │
                    │   ┌──────────┐  ┌──────────┐      │
                    │   │ Frontend │  │ Backend  │      │
                    │   │ (Nginx)  │  │ (Node.js)│      │
                    │   └──────────┘  └────┬─────┘      │
                    │                      │            │
                    │                      ▼            │
                    │               ┌──────────┐        │
                    │               │ MongoDB  │        │
                    │               └────┬─────┘        │
                    │                    │              │
                    │                    ▼              │
                    │           ┌──────────────┐        │
                    │           │Persistent Vol│        │
                    │           └──────────────┘        │
                    └─────────────────────────────────────┘
```

---

## Target Environment
- **Servers:** 2x AlmaLinux servers
- **Kubernetes:** kubeadm cluster
- **Container Runtime:** containerd

---

## Quick Start

### Option 1: Automated Deployment (Python Script)
```bash
cd scripts
pip install -r requirements.txt
python deploy.py
```

### Option 2: Manual Deployment (kubectl)
```bash
cd k8s
kubectl apply -f namespace.yaml
kubectl apply -f mongodb-pv.yaml
kubectl apply -f mongodb.yaml
kubectl apply -f backend.yaml
kubectl apply -f frontend.yaml
kubectl apply -f ingress.yaml
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/texts` | Get all saved texts |
| POST | `/api/texts` | Add new text `{"text": "your text"}` |

---

## Documentation

| Document | Description |
|----------|-------------|
| [Setup Guide](docs/SETUP_GUIDE.md) | Complete setup on AlmaLinux servers |
| [Scaling Guide](docs/SCALING_GUIDE.md) | How to scale for large deployments |

---

## Verify Deployment

```bash
# Check all resources
kubectl get all -n two-tier-app

# Check pods are running
kubectl get pods -n two-tier-app

# Check ingress
kubectl get ingress -n two-tier-app

# View logs
kubectl logs -f deployment/backend -n two-tier-app
```

---

## Cleanup

```bash
kubectl delete namespace two-tier-app
kubectl delete pv mongodb-pv
```

---

## Author
**Shubham** | January 2026

# Scaling Guide for Large Deployments

This guide explains how to scale the 2-tier application for production and large deployments.

---

## 1. Horizontal Pod Autoscaling (HPA)

Automatically scale pods based on CPU/memory usage.

### Enable HPA for Backend
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
  namespace: two-tier-app
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

### Enable HPA for Frontend
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: frontend-hpa
  namespace: two-tier-app
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: frontend
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

---

## 2. Manual Scaling

### Scale using kubectl
```bash
# Scale backend to 5 replicas
kubectl scale deployment backend --replicas=5 -n two-tier-app

# Scale frontend to 5 replicas
kubectl scale deployment frontend --replicas=5 -n two-tier-app
```

### Scale in YAML (edit deployment)
```yaml
spec:
  replicas: 5  # Change from 1 to desired number
```

---

## 3. Database Scaling (MongoDB)

### Option A: MongoDB ReplicaSet (High Availability)
For production, use MongoDB ReplicaSet instead of single instance:

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: mongodb
  namespace: two-tier-app
spec:
  serviceName: mongodb
  replicas: 3
  selector:
    matchLabels:
      app: mongodb
  template:
    metadata:
      labels:
        app: mongodb
    spec:
      containers:
        - name: mongodb
          image: mongo:6.0
          command:
            - mongod
            - "--replSet"
            - "rs0"
            - "--bind_ip_all"
          ports:
            - containerPort: 27017
          volumeMounts:
            - name: mongodb-data
              mountPath: /data/db
  volumeClaimTemplates:
    - metadata:
        name: mongodb-data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 10Gi
```

### Option B: External Managed Database
For large scale, use managed services:
- MongoDB Atlas
- AWS DocumentDB
- Azure Cosmos DB

---

## 4. Resource Limits

Add resource requests and limits to prevent resource starvation:

```yaml
containers:
  - name: backend
    resources:
      requests:
        memory: "128Mi"
        cpu: "100m"
      limits:
        memory: "512Mi"
        cpu: "500m"
```

---

## 5. Multi-Node Cluster Setup

### For your 2 AlmaLinux servers:

**Server 1 (Master Node):**
- Runs Kubernetes control plane
- Can also run workloads

**Server 2 (Worker Node):**
- Runs application workloads
- Provides additional capacity

### Setup Commands:
```bash
# On Master (Server 1)
kubeadm init --pod-network-cidr=10.244.0.0/16

# On Worker (Server 2)
kubeadm join <master-ip>:6443 --token <token> --discovery-token-ca-cert-hash <hash>
```

---

## 6. Ingress Scaling

### Multiple Ingress Controller Replicas
```bash
# Scale NGINX Ingress Controller
kubectl scale deployment ingress-nginx-controller --replicas=3 -n ingress-nginx
```

### Load Balancer (Production)
Use external load balancer in front of Ingress:
- HAProxy
- MetalLB (for bare metal)
- Cloud Load Balancer (AWS ALB, Azure LB)

---

## 7. Storage Scaling

### Use StorageClass for Dynamic Provisioning
```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-storage
provisioner: kubernetes.io/no-provisioner
volumeBindingMode: WaitForFirstConsumer
```

### Increase PV Size
```bash
# Edit PVC to request more storage
kubectl edit pvc mongodb-pvc -n two-tier-app
```

---

## 8. Monitoring for Scaling Decisions

### Install Metrics Server
```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

### Check Resource Usage
```bash
# Pod resource usage
kubectl top pods -n two-tier-app

# Node resource usage
kubectl top nodes
```

---

## 9. Scaling Summary Table

| Component | Small (Dev) | Medium | Large (Prod) |
|-----------|-------------|--------|--------------|
| Frontend Replicas | 1 | 3 | 5-10 (HPA) |
| Backend Replicas | 1 | 3 | 5-10 (HPA) |
| MongoDB | 1 (standalone) | 3 (ReplicaSet) | Managed Service |
| Ingress Controllers | 1 | 2 | 3+ |
| Nodes | 1 | 2 | 3+ |

---

## 10. Quick Scaling Commands

```bash
# View current replicas
kubectl get deployments -n two-tier-app

# Scale all at once
kubectl scale deployment frontend backend --replicas=3 -n two-tier-app

# Check HPA status
kubectl get hpa -n two-tier-app

# Watch pods scaling
kubectl get pods -n two-tier-app -w
```

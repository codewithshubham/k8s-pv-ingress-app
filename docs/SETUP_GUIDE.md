# Setup Guide - 2-Tier Application on AlmaLinux

Complete step-by-step guide to deploy the application on 2 AlmaLinux servers.

---

## Prerequisites

- 2 AlmaLinux servers (AlmaLinux 8 or 9)
- Root or sudo access
- Servers can communicate with each other
- Minimum 2GB RAM, 2 CPU per server

---

## Server Roles

| Server | Role | IP (example) |
|--------|------|--------------|
| Server 1 | Master Node | 192.168.1.100 |
| Server 2 | Worker Node | 192.168.1.101 |

---

## Part 1: Prepare Both Servers

Run these commands on **BOTH** servers:

### 1.1 Update System
```bash
sudo dnf update -y
```

### 1.2 Disable SELinux (for simplicity)
```bash
sudo setenforce 0
sudo sed -i 's/^SELINUX=enforcing/SELINUX=permissive/' /etc/selinux/config
```

### 1.3 Disable Swap
```bash
sudo swapoff -a
sudo sed -i '/ swap / s/^/#/' /etc/fstab
```

### 1.4 Enable Required Kernel Modules
```bash
cat <<EOF | sudo tee /etc/modules-load.d/k8s.conf
overlay
br_netfilter
EOF

sudo modprobe overlay
sudo modprobe br_netfilter
```

### 1.5 Set Kernel Parameters
```bash
cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
net.bridge.bridge-nf-call-iptables  = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward                 = 1
EOF

sudo sysctl --system
```

### 1.6 Configure Firewall (or disable for testing)
```bash
# Option A: Disable firewall (testing only)
sudo systemctl stop firewalld
sudo systemctl disable firewalld

# Option B: Open required ports (production)
sudo firewall-cmd --permanent --add-port=6443/tcp    # API server
sudo firewall-cmd --permanent --add-port=2379-2380/tcp  # etcd
sudo firewall-cmd --permanent --add-port=10250/tcp  # Kubelet
sudo firewall-cmd --permanent --add-port=10259/tcp  # Scheduler
sudo firewall-cmd --permanent --add-port=10257/tcp  # Controller
sudo firewall-cmd --permanent --add-port=30000-32767/tcp  # NodePort
sudo firewall-cmd --reload
```

---

## Part 2: Install Container Runtime (Both Servers)

### 2.1 Install containerd
```bash
sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo dnf install -y containerd.io
```

### 2.2 Configure containerd
```bash
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
```

### 2.3 Start containerd
```bash
sudo systemctl enable containerd
sudo systemctl start containerd
```

---

## Part 3: Install Kubernetes (Both Servers)

### 3.1 Add Kubernetes Repository
```bash
cat <<EOF | sudo tee /etc/yum.repos.d/kubernetes.repo
[kubernetes]
name=Kubernetes
baseurl=https://pkgs.k8s.io/core:/stable:/v1.29/rpm/
enabled=1
gpgcheck=1
gpgkey=https://pkgs.k8s.io/core:/stable:/v1.29/rpm/repodata/repomd.xml.key
EOF
```

### 3.2 Install Kubernetes Components
```bash
sudo dnf install -y kubelet kubeadm kubectl
sudo systemctl enable kubelet
```

---

## Part 4: Initialize Master Node (Server 1 Only)

### 4.1 Initialize Cluster
```bash
sudo kubeadm init --pod-network-cidr=10.244.0.0/16
```

### 4.2 Setup kubectl for Your User
```bash
mkdir -p $HOME/.kube
sudo cp /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

### 4.3 Save the Join Command
After init, you'll see a command like:
```
kubeadm join 192.168.1.100:6443 --token xxxxx --discovery-token-ca-cert-hash sha256:xxxxx
```
**Save this command for Server 2!**

### 4.4 Install Network Plugin (Flannel)
```bash
kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml
```

---

## Part 5: Join Worker Node (Server 2 Only)

### 5.1 Run Join Command
Use the command from Step 4.3:
```bash
sudo kubeadm join 192.168.1.100:6443 --token xxxxx --discovery-token-ca-cert-hash sha256:xxxxx
```

### 5.2 Verify on Master (Server 1)
```bash
kubectl get nodes
```
Should show:
```
NAME       STATUS   ROLES           AGE   VERSION
server1    Ready    control-plane   5m    v1.29.x
server2    Ready    <none>          1m    v1.29.x
```

---

## Part 6: Install NGINX Ingress Controller (Server 1)

```bash
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.9.4/deploy/static/provider/baremetal/deploy.yaml
```

Verify:
```bash
kubectl get pods -n ingress-nginx
```

---

## Part 7: Install Docker (for building images - Server 1)

```bash
sudo dnf install -y docker-ce docker-ce-cli
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker $USER
```
**Log out and back in for group changes.**

---

## Part 8: Build and Load Container Images (Server 1)

### 8.1 Copy Project Files to Server
Copy the `2-tier-application` folder to Server 1.

### 8.2 Build Images
```bash
cd 2-tier-application

# Build backend image
docker build -t two-tier-backend:latest ./backend

# Build frontend image
docker build -t two-tier-frontend:latest ./frontend
```

### 8.3 Save Images for Worker Node
```bash
docker save two-tier-backend:latest -o backend.tar
docker save two-tier-frontend:latest -o frontend.tar

# Copy to Server 2
scp backend.tar frontend.tar user@192.168.1.101:~
```

### 8.4 Load Images on Worker Node (Server 2)
```bash
# On Server 2
sudo ctr -n k8s.io images import backend.tar
sudo ctr -n k8s.io images import frontend.tar
```

---

## Part 9: Create Storage Directory (Both Servers)

```bash
sudo mkdir -p /mnt/data/mongodb
sudo chmod 777 /mnt/data/mongodb
```

---

## Part 10: Deploy Application (Server 1)

### Option A: Using Python Script
```bash
cd 2-tier-application/scripts
pip install -r requirements.txt
python deploy.py
```

### Option B: Using kubectl
```bash
cd 2-tier-application/k8s

kubectl apply -f namespace.yaml
kubectl apply -f mongodb-pv.yaml
kubectl apply -f mongodb.yaml
kubectl apply -f backend.yaml
kubectl apply -f frontend.yaml
kubectl apply -f ingress.yaml
```

---

## Part 11: Verify Deployment

### Check All Resources
```bash
kubectl get all -n two-tier-app
```

### Check Pods
```bash
kubectl get pods -n two-tier-app
```
Expected output:
```
NAME                        READY   STATUS    RESTARTS   AGE
backend-xxxxx               1/1     Running   0          1m
frontend-xxxxx              1/1     Running   0          1m
mongodb-xxxxx               1/1     Running   0          1m
```

### Check Ingress
```bash
kubectl get ingress -n two-tier-app
```

---

## Part 12: Access the Application

### Get Ingress NodePort
```bash
kubectl get svc -n ingress-nginx
```
Look for the NodePort (e.g., 30080 for HTTP).

### Access in Browser
```
http://192.168.1.100:30080
```

Or add to `/etc/hosts` on your local machine:
```
192.168.1.100  myapp.local
```
Then access: `http://myapp.local:30080`

---

## Troubleshooting

### Check Pod Logs
```bash
kubectl logs -f deployment/backend -n two-tier-app
kubectl logs -f deployment/frontend -n two-tier-app
kubectl logs -f deployment/mongodb -n two-tier-app
```

### Check Pod Events
```bash
kubectl describe pod <pod-name> -n two-tier-app
```

### Restart Deployment
```bash
kubectl rollout restart deployment backend -n two-tier-app
```

---

## Cleanup

To remove everything:
```bash
kubectl delete namespace two-tier-app
kubectl delete pv mongodb-pv
```

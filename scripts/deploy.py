"""
Automated Deployment Script for 2-Tier Application
Uses Kubernetes Python API to deploy all resources
"""

from kubernetes import client, config
import yaml
import os
import time

# Path to k8s manifests
K8S_DIR = os.path.join(os.path.dirname(__file__), '..', 'k8s')

def load_kube_config():
    """Load Kubernetes configuration"""
    try:
        # Try in-cluster config first (when running inside K8s)
        config.load_incluster_config()
        print("✓ Loaded in-cluster config")
    except:
        # Fall back to kubeconfig file
        config.load_kube_config()
        print("✓ Loaded kubeconfig from ~/.kube/config")

def read_yaml(filename):
    """Read YAML file and return all documents"""
    filepath = os.path.join(K8S_DIR, filename)
    with open(filepath, 'r') as f:
        return list(yaml.safe_load_all(f))

def create_namespace(api):
    """Create namespace"""
    print("\n[1/6] Creating Namespace...")
    docs = read_yaml('namespace.yaml')
    for doc in docs:
        try:
            api.create_namespace(body=doc)
            print(f"  ✓ Namespace '{doc['metadata']['name']}' created")
        except client.exceptions.ApiException as e:
            if e.status == 409:
                print(f"  - Namespace already exists")
            else:
                raise e

def create_persistent_volume(api):
    """Create PV and PVC"""
    print("\n[2/6] Creating Persistent Volume...")
    docs = read_yaml('mongodb-pv.yaml')
    for doc in docs:
        kind = doc['kind']
        name = doc['metadata']['name']
        try:
            if kind == 'PersistentVolume':
                api.create_persistent_volume(body=doc)
                print(f"  ✓ PersistentVolume '{name}' created")
            elif kind == 'PersistentVolumeClaim':
                namespace = doc['metadata'].get('namespace', 'default')
                api.create_namespaced_persistent_volume_claim(namespace=namespace, body=doc)
                print(f"  ✓ PersistentVolumeClaim '{name}' created")
        except client.exceptions.ApiException as e:
            if e.status == 409:
                print(f"  - {kind} '{name}' already exists")
            else:
                raise e

def create_deployment_and_service(apps_api, core_api, filename, component_name):
    """Create deployment and service from a YAML file"""
    docs = read_yaml(filename)
    for doc in docs:
        kind = doc['kind']
        name = doc['metadata']['name']
        namespace = doc['metadata'].get('namespace', 'default')
        try:
            if kind == 'Deployment':
                apps_api.create_namespaced_deployment(namespace=namespace, body=doc)
                print(f"  ✓ Deployment '{name}' created")
            elif kind == 'Service':
                core_api.create_namespaced_service(namespace=namespace, body=doc)
                print(f"  ✓ Service '{name}' created")
        except client.exceptions.ApiException as e:
            if e.status == 409:
                print(f"  - {kind} '{name}' already exists")
            else:
                raise e

def create_ingress(networking_api):
    """Create Ingress"""
    print("\n[6/6] Creating Ingress...")
    docs = read_yaml('ingress.yaml')
    for doc in docs:
        name = doc['metadata']['name']
        namespace = doc['metadata'].get('namespace', 'default')
        try:
            networking_api.create_namespaced_ingress(namespace=namespace, body=doc)
            print(f"  ✓ Ingress '{name}' created")
        except client.exceptions.ApiException as e:
            if e.status == 409:
                print(f"  - Ingress '{name}' already exists")
            else:
                raise e

def main():
    """Main deployment function"""
    print("=" * 50)
    print("2-Tier Application Deployment Script")
    print("=" * 50)
    
    # Load Kubernetes config
    load_kube_config()
    
    # Initialize API clients
    core_api = client.CoreV1Api()
    apps_api = client.AppsV1Api()
    networking_api = client.NetworkingV1Api()
    
    # Step 1: Create Namespace
    create_namespace(core_api)
    
    # Step 2: Create Persistent Volume
    create_persistent_volume(core_api)
    
    # Step 3: Deploy MongoDB
    print("\n[3/6] Deploying MongoDB...")
    create_deployment_and_service(apps_api, core_api, 'mongodb.yaml', 'MongoDB')
    
    # Wait for MongoDB to be ready
    print("  ⏳ Waiting for MongoDB to start...")
    time.sleep(5)
    
    # Step 4: Deploy Backend
    print("\n[4/6] Deploying Backend...")
    create_deployment_and_service(apps_api, core_api, 'backend.yaml', 'Backend')
    
    # Step 5: Deploy Frontend
    print("\n[5/6] Deploying Frontend...")
    create_deployment_and_service(apps_api, core_api, 'frontend.yaml', 'Frontend')
    
    # Step 6: Create Ingress
    create_ingress(networking_api)
    
    print("\n" + "=" * 50)
    print("✅ Deployment Complete!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Check pods: kubectl get pods -n two-tier-app")
    print("2. Check services: kubectl get svc -n two-tier-app")
    print("3. Check ingress: kubectl get ingress -n two-tier-app")

if __name__ == '__main__':
    main()

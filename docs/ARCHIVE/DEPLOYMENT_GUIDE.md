# VoiceForge Deployment Guide

## Quick Deployment Options

| Method | Use Case | Time to Deploy | Skill Level |
|--------|----------|----------------|-------------|
| Docker Compose | Local dev/testing | 5 min | Beginner |
| Kubernetes | Production (single cluster) | 30 min | Intermediate |
| Helm | Production (multi-env) | 15 min | Intermediate |
| Terraform + K8s | Enterprise (full cloud) | 2-3 hours | Advanced |

---

## 1. Docker Compose (Recommended for Development)

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+

### Steps
```bash
# Clone repository
git clone https://github.com/yourusername/voiceforge
cd voiceforge

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend

# Stop
docker-compose down
```

**Access:**
- Frontend: http://localhost:8501
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Metrics: http://localhost:8000/metrics

---

## 2. Kubernetes Manual Deployment

### Prerequisites
- kubectl configured
- Kubernetes cluster 1.24+
- 2 CPU, 4GB RAM minimum

### Steps
```bash
# Create namespace
kubectl apply -f deploy/k8s/namespace.yaml

# Deploy backend + services
kubectl apply -f deploy/k8s/backend.yaml

# Deploy ingress
kubectl apply -f deploy/k8s/ingress.yaml

# Verify
kubectl get all -n voiceforge

# Expose service (if no ingress)
kubectl port-forward -n voiceforge svc/voiceforge-backend 8000:80
```

### Configure Secrets
```bash
kubectl create secret generic voiceforge-secrets \
  --from-literal=redis-url="redis://redis:6379/0" \
  --from-literal=encryption-key="YOUR_FERNET_KEY_HERE" \
  -n voiceforge
```

Generate encryption key:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## 3. Helm Deployment (Recommended for Production)

### Prerequisites
- Helm 3.8+
- Kubernetes cluster

### Steps
```bash
# Install from local chart
helm install voiceforge ./deploy/helm/voiceforge \
  --namespace voiceforge \
  --create-namespace \
  --set redis.enabled=true \
  --set autoscaling.enabled=true \
  --set ingress.hosts[0].host=api.yourdomain.com

# Upgrade existing
helm upgrade voiceforge ./deploy/helm/voiceforge -n voiceforge

# Customize values
helm install voiceforge ./deploy/helm/voiceforge -f custom-values.yaml

# Uninstall
helm uninstall voiceforge -n voiceforge
```

### Production values.yaml
```yaml
replicaCount: 3

image:
  repository: yourregistry/voiceforge-backend
  tag: v1.0.0

resources:
  limits:
    cpu: 2000m
    memory: 4Gi
  requests:
    cpu: 500m
    memory: 1Gi

autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 20
  targetCPUUtilizationPercentage: 70

ingress:
  enabled: true
  className: nginx
  hosts:
    - host: api.voiceforge.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: voiceforge-tls
      hosts:
        - api.voiceforge.com

persistence:
  enabled: true
  size: 50Gi
  storageClassName: fast-ssd

redis:
  enabled: true
  master:
    persistence:
      size: 5Gi
```

---

## 4. Terraform + AWS (Full Cloud Setup)

### What Gets Provisioned
- VPC with public/private subnets
- NAT Gateway
- EKS Cluster (2 node groups)
- ElastiCache Redis
- Security Groups
- IAM Roles

### Prerequisites
- Terraform 1.0+
- AWS CLI configured
- Required permissions (VPC, EKS, ElastiCache)

### Steps

#### 4.1 Initialize Terraform
```bash
cd deploy/terraform

# Initialize
terraform init

# Review plan
terraform plan

# Apply (creates S3 backend first)
terraform apply -target=aws_s3_bucket.terraform_state
terraform apply
```

#### 4.2 Configure kubectl
```bash
# Get cluster credentials
aws eks update-kubeconfig --name voiceforge-cluster --region us-east-1

# Verify
kubectl get nodes
```

#### 4.3 Deploy to EKS
```bash
# Use Helm to deploy to the new cluster
helm install voiceforge ./deploy/helm/voiceforge \
  --namespace voiceforge \
  --create-namespace \
  --set redis.enabled=false \
  --set env.REDIS_URL="$(terraform output -raw redis_endpoint)"
```

#### 4.4 Cleanup
```bash
# Delete K8s resources first
helm uninstall voiceforge -n voiceforge

# Destroy infrastructure
terraform destroy
```

### Cost Estimate (us-east-1)
| Resource | Monthly Cost |
|----------|-------------|
| EKS Cluster | $73 |
| t3.medium nodes (2x) | ~$60 |
| ElastiCache (t3.micro) | ~$12 |
| NAT Gateway | ~$32 |
| **Total** | **~$177/month** |

---

## 5. Monitoring Setup

### Install Prometheus + Grafana (Helm)
```bash
# Add Prometheus repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install kube-prometheus-stack
helm install prometheus prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace

# Access Grafana
kubectl port-forward -n monitoring svc/prometheus-grafana 3000:80
# Username: admin, Password: prom-operator
```

### Import VoiceForge Dashboard
1. Open Grafana at http://localhost:3000
2. Navigate to **Dashboards → Import**
3. Upload `deploy/monitoring/grafana-dashboard.json`
4. Select Prometheus datasource
5. Click Import

### Deploy Prometheus Rules
```bash
kubectl apply -f deploy/monitoring/prometheus-rules.yaml
```

**Alerts will fire when:**
- Error rate > 5%
- p95 latency > 2s
- Pod restarts > 3 in 1 hour
- CPU > 80% for 10 min
- Memory > 90% for 10 min

---

## 6. CI/CD Pipeline

### GitHub Actions (Pre-configured)
Workflows are in `.github/workflows/`:
- `backend-ci.yml`: Runs on push (lint, test)
- `ci.yml`: General checks

### Trigger Conditions
- **Push** to `main` branch
- **Pull Request** to `main`

### Manual Test
```bash
# Lint
cd backend
flake8 . --config=.flake8

# Tests
pytest
```

---

## 7. Security Checklist

Before deploying to production:

- [ ] Generate unique `ENCRYPTION_KEY`
- [ ] Set strong `JWT_SECRET_KEY`
- [ ] Configure `REDIS_PASSWORD`
- [ ] Enable TLS on ingress (cert-manager)
- [ ] Run penetration tests: `python tests/security/security_tests.py`
- [ ] Review IAM roles (principle of least privilege)
- [ ] Enable audit logging
- [ ] Set up backup strategy
- [ ] Configure monitoring alerts
- [ ] Test disaster recovery

---

## 8. Scaling Guidelines

### Horizontal Scaling (HPA)
```yaml
# Already configured in Helm chart
autoscaling:
  enabled: true
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
```

### When to Scale
| Load | Replicas | Node Type |
|------|----------|-----------|
| < 100 RPS | 2-3 | t3.medium |
| 100-500 RPS | 3-7 | t3.large |
| 500-2000 RPS | 7-15 | c5.xlarge |
| > 2000 RPS | 15+ | c5.2xlarge + GPU |

### Database Scaling
- **SQLite**: Good for <100 concurrent users
- **PostgreSQL**: Required at scale (RDS recommended)
- **Redis**: Use ElastiCache cluster mode for >1000 RPS

---

## 9. Troubleshooting

### Pods not starting
```bash
kubectl describe pod -n voiceforge <pod-name>
kubectl logs -n voiceforge <pod-name>
```

### Common issues:
- **ImagePullBackOff**: Check image registry/credentials
- **CrashLoopBackOff**: Check logs for startup errors
- **Pending**: Check resource requests vs node capacity

### Health checks failing
```bash
# Test health endpoint
curl http://localhost:8000/health

# Check Redis connectivity
kubectl exec -it -n voiceforge <pod-name> -- redis-cli -h redis-master ping
```

### High latency
1. Check Grafana dashboard
2. Review HPA scaling events
3. Increase replicas manually: `kubectl scale deployment voiceforge-backend --replicas=5 -n voiceforge`

---

## 10. Backup & Disaster Recovery

### Database Backup
```bash
# SQLite
kubectl exec -n voiceforge <pod-name> -- sqlite3 /app/voiceforge.db .dump > backup.sql

# PostgreSQL (if using RDS)
aws rds create-db-snapshot --db-instance-identifier voiceforge-db --db-snapshot-identifier backup-$(date +%Y%m%d)
```

### Persistent Volume Backup
```bash
# Create snapshot (AWS EBS)
kubectl get pv  # Find volume ID
aws ec2 create-snapshot --volume-id <volume-id>
```

### Recovery
```bash
# Restore from backup
kubectl cp backup.sql voiceforge-backend-xyz:/app/backup.sql
kubectl exec -n voiceforge voiceforge-backend-xyz -- sqlite3 /app/voiceforge.db < /app/backup.sql
```

---

## Support

- **Docs**: [docs/](../docs/)
- **Issues**: GitHub Issues
- **Slack**: [Community Slack](https://slack.voiceforge.io)

---

**Last Updated**: February 18, 2026

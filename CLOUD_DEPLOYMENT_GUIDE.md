# ☁️ Google Cloud Deployment Guide

## Overview

Deploy your Home Repair Cost API to Google Cloud using **Cloud Run** (serverless containers) and **Cloud SQL PostgreSQL** (managed database) for a production-ready, scalable solution.

## 🏗️ Architecture

```
Internet → Cloud Run (API) → Cloud SQL (PostgreSQL)
                ↓
           Container Registry
```

**Benefits:**
- ✅ **Serverless**: Auto-scaling, pay-per-use
- ✅ **Managed Database**: Automated backups, high availability
- ✅ **Global**: Deploy to multiple regions
- ✅ **Secure**: VPC, IAM, encrypted connections
- ✅ **Cost-Effective**: Scale to zero when unused

## 🚀 Quick Deployment

### Prerequisites

1. **Google Cloud Project**
   ```bash
   # Create a new project
   gcloud projects create your-repair-api-project
   gcloud config set project your-repair-api-project
   
   # Enable billing (required for Cloud SQL)
   gcloud billing accounts list
   gcloud billing projects link your-repair-api-project --billing-account=BILLING_ACCOUNT_ID
   ```

2. **Install gcloud CLI**
   ```bash
   # macOS
   brew install google-cloud-sdk
   
   # Authenticate
   gcloud auth login
   gcloud auth application-default login
   ```

### One-Command Deployment

```bash
# 1. Update project ID in deploy-cloud.sh
sed -i 's/your-project-id/your-repair-api-project/' deploy-cloud.sh

# 2. Deploy everything
./deploy-cloud.sh
```

**What this does:**
- ✅ Creates Cloud SQL PostgreSQL instance
- ✅ Sets up database and user with secure password
- ✅ Builds Docker image optimized for Cloud Run
- ✅ Deploys API with Cloud SQL connection
- ✅ Returns service URL and connection details

## 📋 Manual Deployment Steps

### Step 1: Set Up Cloud SQL

```bash
# Enable APIs
gcloud services enable sqladmin.googleapis.com

# Create PostgreSQL instance
gcloud sql instances create repair-cost-db \
    --database-version=POSTGRES_14 \
    --tier=db-f1-micro \
    --region=us-central1 \
    --storage-type=SSD \
    --storage-size=10GB \
    --backup

# Create database
gcloud sql databases create repair_costs --instance=repair-cost-db

# Create user with secure password
DB_PASSWORD=$(openssl rand -base64 32)
gcloud sql users create repair_api \
    --instance=repair-cost-db \
    --password="$DB_PASSWORD"
```

### Step 2: Build and Deploy

```bash
# Build Docker image for Cloud Run
docker build -f Dockerfile.cloud -t gcr.io/your-project/repair-cost-api .

# Push to Container Registry
docker push gcr.io/your-project/repair-cost-api

# Deploy to Cloud Run
gcloud run deploy repair-cost-api \
    --image gcr.io/your-project/repair-cost-api \
    --region us-central1 \
    --platform managed \
    --allow-unauthenticated \
    --port 8080 \
    --memory 1Gi \
    --set-cloudsql-instances your-project:us-central1:repair-cost-db \
    --set-env-vars "DATABASE_URL=postgresql://repair_api:$DB_PASSWORD@localhost:5432/repair_costs?host=/cloudsql/your-project:us-central1:repair-cost-db"
```

## 🔧 Configuration Details

### Environment Variables

| Variable | Development | Production (Cloud Run) |
|----------|-------------|----------------------|
| `DATABASE_URL` | `sqlite:///./data/repair_costs.db` | `postgresql://repair_api:password@localhost:5432/repair_costs?host=/cloudsql/project:region:instance` |
| `ENVIRONMENT` | `development` | `production` |
| `PORT` | `8000` | `8080` (Cloud Run) |
| `WORKERS` | `1` | `1` (Cloud Run handles scaling) |

### Cloud SQL Connection

**Cloud Run automatically provides:**
- Cloud SQL Proxy connection
- Secure Unix socket at `/cloudsql/`
- No need for IP whitelisting
- Encrypted connections

### Resource Configuration

```yaml
# Cloud Run Service Configuration
CPU: 1 vCPU
Memory: 1 GiB
Max Instances: 10
Min Instances: 0 (scale to zero)
Timeout: 300 seconds
Concurrency: 80 requests per instance
```

```yaml
# Cloud SQL Configuration
Instance Type: db-f1-micro (1 vCPU, 0.6 GB RAM)
Storage: 10 GB SSD
Backups: Daily automated backups
Maintenance: Sunday 3:00 AM
```

## 💰 Cost Estimation

### Cloud Run (Pay per use)
- **Requests**: $0.40 per million requests
- **CPU**: $0.00002400 per vCPU-second
- **Memory**: $0.00000250 per GiB-second
- **Free tier**: 2 million requests/month

**Example**: 100,000 API calls/month ≈ **$2-5/month**

### Cloud SQL PostgreSQL
- **db-f1-micro**: ~$9.37/month
- **Storage**: $0.17/GB/month (10GB = $1.70/month)
- **Backups**: $0.08/GB/month

**Total estimated cost: $15-20/month** for moderate usage

## 🔒 Security Features

### Built-in Security
- ✅ **HTTPS**: Automatic SSL certificates
- ✅ **IAM**: Google Cloud identity and access management
- ✅ **VPC**: Private network for Cloud SQL
- ✅ **Encryption**: Data encrypted at rest and in transit
- ✅ **Secrets**: Cloud Secret Manager integration

### API Security
- ✅ **API Key Authentication**: Your existing system
- ✅ **Rate Limiting**: Configurable per key
- ✅ **Input Validation**: Pydantic models
- ✅ **CORS**: Configurable for web apps

## 📊 Monitoring & Logging

### Cloud Run Monitoring
```bash
# View logs
gcloud run services logs tail repair-cost-api --region=us-central1

# Monitor metrics
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=repair-cost-api"
```

### Cloud SQL Monitoring
```bash
# Database performance
gcloud sql operations list --instance=repair-cost-db

# Connection monitoring
gcloud logging read "resource.type=cloudsql_database"
```

### Custom Health Checks
- **Endpoint**: `/api/v1/health`
- **Cloud Run**: Automatic health monitoring
- **Uptime Monitoring**: Configure in Cloud Console

## 🔄 CI/CD Pipeline

### Cloud Build (Automated)

```yaml
# cloudbuild.yaml already configured for:
# - Automatic builds on git push
# - Docker image optimization
# - Zero-downtime deployments
# - Environment variable management
```

### GitHub Actions Integration

```yaml
# .github/workflows/deploy.yml
name: Deploy to Cloud Run
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: google-github-actions/setup-gcloud@v0
        with:
          service_account_key: ${{ secrets.GCP_SA_KEY }}
          project_id: your-project
      - run: gcloud builds submit --config cloudbuild.yaml
```

## 🎯 Performance Optimization

### Cloud Run Optimizations
- **Cold Start**: < 2 seconds with optimized Docker image
- **Auto-scaling**: 0 to 10 instances based on traffic
- **Connection Pooling**: PostgreSQL connection optimization
- **Memory**: 1 GiB for optimal performance

### Database Optimizations
- **Connection Pooling**: SQLAlchemy pool configuration
- **Indexes**: Optimized for repair lookups
- **Query Optimization**: Efficient PostgreSQL queries

## 🔧 Maintenance

### Backup Strategy
```bash
# Manual backup
gcloud sql export sql repair-cost-db gs://your-backup-bucket/backup-$(date +%Y%m%d).sql --database=repair_costs

# Automated backups (enabled by default)
gcloud sql instances patch repair-cost-db --backup-start-time=03:00
```

### Database Updates
```bash
# Update repair data
psql -h /cloudsql/your-project:us-central1:repair-cost-db -U repair_api repair_costs
```

### Scaling
```bash
# Scale Cloud Run
gcloud run services update repair-cost-api --region=us-central1 --max-instances=50

# Scale Cloud SQL
gcloud sql instances patch repair-cost-db --tier=db-n1-standard-1
```

## 🌍 Multi-Region Deployment

### Global Setup
```bash
# Deploy to multiple regions
for region in us-central1 us-east1 europe-west1; do
  gcloud run deploy repair-cost-api-$region \
    --image gcr.io/your-project/repair-cost-api \
    --region $region \
    --platform managed
done

# Global load balancer
gcloud compute backend-services create repair-api-backend --global
```

## 🚨 Troubleshooting

### Common Issues

**1. Cloud SQL Connection Failed**
```bash
# Check Cloud SQL proxy
gcloud sql instances describe repair-cost-db
gcloud sql users list --instance=repair-cost-db
```

**2. Cold Start Timeouts**
```bash
# Increase timeout
gcloud run services update repair-cost-api --timeout=300
```

**3. Memory Issues**
```bash
# Increase memory
gcloud run services update repair-cost-api --memory=2Gi
```

### Debug Commands
```bash
# Service status
gcloud run services describe repair-cost-api --region=us-central1

# Live logs
gcloud run services logs tail repair-cost-api --region=us-central1

# Database status
gcloud sql instances describe repair-cost-db
```

## ✅ Deployment Checklist

### Pre-deployment
- [ ] Google Cloud project created and billing enabled
- [ ] gcloud CLI installed and authenticated
- [ ] Project ID updated in configuration files
- [ ] Database password generated securely

### Post-deployment
- [ ] Health check endpoint responding
- [ ] API key creation working
- [ ] Database contains 48 repair types
- [ ] Performance monitoring configured
- [ ] Backup strategy implemented
- [ ] Documentation updated with URLs

### Testing
```bash
# Test deployment
SERVICE_URL=$(gcloud run services describe repair-cost-api --region=us-central1 --format="value(status.url)")

# Health check
curl "$SERVICE_URL/api/v1/health"

# Create API key
curl -X POST "$SERVICE_URL/api/v1/auth/create-key" -H "Content-Type: application/json" -d '{"name": "Production Test"}'

# Test repair cost
curl "$SERVICE_URL/api/v1/repair-cost/electrical_panel_replacement?zip_code=90210" -H "X-API-Key: your-key"
```

## 🎉 Success!

Your API is now running on Google Cloud with:
- **Serverless scaling**: Handles traffic spikes automatically
- **Managed database**: PostgreSQL with automatic backups
- **Global reach**: Deploy to multiple regions
- **Enterprise security**: Google Cloud's security model
- **Cost optimization**: Pay only for what you use

**Next steps**: Integrate with your Property Inspection Analyzer using the Cloud Run service URL! 🚀
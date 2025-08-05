#!/bin/bash

# Simplified Google Cloud deployment script 
set -e

# Configuration
PROJECT_ID="aim-07"
REGION="us-central1"
DB_INSTANCE_NAME="repair-cost-db"
DB_NAME="repair_costs"
DB_USER="repair_api"
SERVICE_NAME="repair-cost-api"

echo "🚀 Simplified Cloud Deployment"
echo "Project: $PROJECT_ID"

# Generate secure password for database user (reuse if exists)
DB_PASSWORD=$(openssl rand -base64 32)

# Enable required APIs
echo "🔧 Enabling required APIs..."
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com

# Update database user password (database and instance should already exist)
echo "🔑 Updating database user password..."
gcloud sql users set-password $DB_USER \
    --instance=$DB_INSTANCE_NAME \
    --password="$DB_PASSWORD" \
    --project=$PROJECT_ID

# Build Docker image locally and push
echo "🏗️ Building Docker image..."
IMAGE_TAG="gcr.io/$PROJECT_ID/$SERVICE_NAME:$(date +%Y%m%d-%H%M%S)"

# Enable Container Registry API
gcloud services enable containerregistry.googleapis.com

# Configure Docker for GCR
gcloud auth configure-docker --quiet

# Build the image for linux/amd64 platform (Cloud Run requirement)
# Use buildx with single platform output to avoid multi-arch manifest issues
docker buildx create --use --name cloudrun-builder || true
docker buildx build --platform linux/amd64 --load -f Dockerfile.cloud -t $IMAGE_TAG .

# Push to Container Registry
echo "📦 Pushing to Container Registry..."
docker push $IMAGE_TAG

# Deploy to Cloud Run
echo "🚀 Deploying to Cloud Run..."
DATABASE_URL="postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME?host=/cloudsql/$PROJECT_ID:$REGION:$DB_INSTANCE_NAME"

gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_TAG \
    --region $REGION \
    --platform managed \
    --allow-unauthenticated \
    --port 8080 \
    --memory 1Gi \
    --cpu 1 \
    --max-instances 10 \
    --timeout 300 \
    --set-env-vars "ENVIRONMENT=production,DATABASE_URL=$DATABASE_URL" \
    --add-cloudsql-instances "$PROJECT_ID:$REGION:$DB_INSTANCE_NAME" \
    --project $PROJECT_ID

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)" --project=$PROJECT_ID)

echo "✅ Deployment completed successfully!"
echo "🌍 Service URL: $SERVICE_URL"
echo "📋 API Documentation: $SERVICE_URL/docs"
echo "❤️ Health Check: $SERVICE_URL/api/v1/health"
echo ""
echo "🔑 Database Connection Details:"
echo "Instance: $PROJECT_ID:$REGION:$DB_INSTANCE_NAME"
echo "Database: $DB_NAME"
echo "User: $DB_USER"
echo "Password: $DB_PASSWORD"
echo ""
echo "🧪 Quick Test:"
echo "curl \"$SERVICE_URL/api/v1/health\""
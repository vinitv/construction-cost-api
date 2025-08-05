#!/bin/bash

# Google Cloud deployment script for Repair Cost API
set -e

# Configuration
PROJECT_ID="aim-07"
REGION="us-central1"
DB_INSTANCE_NAME="repair-cost-db"
DB_NAME="repair_costs"
DB_USER="repair_api"
SERVICE_NAME="repair-cost-api"

echo "🚀 Deploying Repair Cost API to Google Cloud"
echo "Project: $PROJECT_ID"
echo "Region: $REGION"

# Check if gcloud is installed and authenticated
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI is not installed. Please install it first."
    exit 1
fi

# Set the project
echo "📋 Setting project to $PROJECT_ID..."
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "🔧 Enabling required APIs..."
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable sql-component.googleapis.com
gcloud services enable sqladmin.googleapis.com

# Create Cloud SQL instance if it doesn't exist
echo "🗄️ Setting up Cloud SQL PostgreSQL instance..."
if ! gcloud sql instances describe $DB_INSTANCE_NAME --quiet 2>/dev/null; then
    echo "Creating Cloud SQL instance: $DB_INSTANCE_NAME"
    gcloud sql instances create $DB_INSTANCE_NAME \
        --database-version=POSTGRES_14 \
        --tier=db-f1-micro \
        --region=$REGION \
        --storage-type=SSD \
        --storage-size=10GB \
        --backup \
        --maintenance-window-day=SUN \
        --maintenance-window-hour=03
else
    echo "Cloud SQL instance $DB_INSTANCE_NAME already exists."
fi

# Create database if it doesn't exist
echo "📊 Setting up database..."
if ! gcloud sql databases describe $DB_NAME --instance=$DB_INSTANCE_NAME --quiet 2>/dev/null; then
    echo "Creating database: $DB_NAME"
    gcloud sql databases create $DB_NAME --instance=$DB_INSTANCE_NAME
else
    echo "Database $DB_NAME already exists."
fi

# Generate secure password for database user
DB_PASSWORD=$(openssl rand -base64 32)

# Create database user if it doesn't exist
echo "👤 Setting up database user..."
if ! gcloud sql users describe $DB_USER --instance=$DB_INSTANCE_NAME --quiet 2>/dev/null; then
    echo "Creating database user: $DB_USER"
    gcloud sql users create $DB_USER \
        --instance=$DB_INSTANCE_NAME \
        --password="$DB_PASSWORD"
else
    echo "Database user $DB_USER already exists. Updating password..."
    gcloud sql users set-password $DB_USER \
        --instance=$DB_INSTANCE_NAME \
        --password="$DB_PASSWORD"
fi

# Build and deploy using Cloud Build
echo "🏗️ Building and deploying application..."
DATABASE_URL="postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME?host=/cloudsql/$PROJECT_ID:$REGION:$DB_INSTANCE_NAME"

gcloud builds submit --config cloudbuild.yaml \
    --substitutions=_REGION=$REGION,_CLOUDSQL_INSTANCE=$PROJECT_ID:$REGION:$DB_INSTANCE_NAME,_DB_NAME=$DB_NAME,_DB_USER=$DB_USER,_DB_PASSWORD=$DB_PASSWORD

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)")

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
echo "💡 Next steps:"
echo "1. Create an API key: curl -X POST \"$SERVICE_URL/api/v1/auth/create-key\" -H \"Content-Type: application/json\" -d '{\"name\": \"Production Key\"}'"
echo "2. Test the API: curl \"$SERVICE_URL/api/v1/health\""
echo "3. Monitor logs: gcloud run services logs tail $SERVICE_NAME --region=$REGION"
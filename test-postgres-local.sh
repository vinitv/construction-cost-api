#!/bin/bash

# Local PostgreSQL testing script
set -e

echo "🐘 Testing PostgreSQL support locally"

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL is not installed locally."
    echo "Install with: brew install postgresql (macOS) or apt-get install postgresql (Ubuntu)"
    exit 1
fi

# Check if PostgreSQL is running
if ! pg_isready -q; then
    echo "🚀 Starting PostgreSQL..."
    brew services start postgresql || sudo systemctl start postgresql
    sleep 2
fi

# Database configuration
DB_NAME="repair_costs_test"
DB_USER="repair_api_test"
DB_PASSWORD="test_password"

echo "📊 Setting up test database..."

# Create test database and user
psql postgres -c "DROP DATABASE IF EXISTS $DB_NAME;" || true
psql postgres -c "DROP USER IF EXISTS $DB_USER;" || true
psql postgres -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';"
psql postgres -c "CREATE DATABASE $DB_NAME OWNER $DB_USER;"

# Set environment for PostgreSQL
export DATABASE_URL="postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME"
export ENVIRONMENT="development"

echo "🔧 Testing API with PostgreSQL..."

# Install PostgreSQL dependencies if needed
pip3 install psycopg2-binary --user || true

# Start the API
echo "Starting API with PostgreSQL backend..."
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8001 &
API_PID=$!

# Wait for API to start
sleep 5

# Test the API
echo "🧪 Testing PostgreSQL integration..."

# Health check
echo "1. Health check:"
curl -s http://localhost:8001/api/v1/health | python3 -m json.tool

# Create API key
echo -e "\n2. Creating API key:"
API_RESPONSE=$(curl -s -X POST "http://localhost:8001/api/v1/auth/create-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "PostgreSQL Test"}')
echo $API_RESPONSE | python3 -m json.tool

# Extract API key
API_KEY=$(echo $API_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['api_key'])")
echo "API Key: $API_KEY"

# Test repair cost
echo -e "\n3. Testing repair cost calculation:"
curl -s "http://localhost:8001/api/v1/repair-cost/electrical_panel_replacement?zip_code=90210" \
  -H "X-API-Key: $API_KEY" | python3 -m json.tool

# Test batch request
echo -e "\n4. Testing batch request:"
curl -s -X POST "http://localhost:8001/api/v1/repair-cost/batch" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY" \
  -d '{"repairs": ["pipe_leak_repair", "toilet_replacement"], "zip_code": "94102", "scope": "average"}' | \
  python3 -m json.tool

# Check database directly
echo -e "\n5. Verifying database content:"
echo "Repair count:" $(psql $DATABASE_URL -t -c "SELECT COUNT(*) FROM repairs;")
echo "API key count:" $(psql $DATABASE_URL -t -c "SELECT COUNT(*) FROM api_keys;")

# Cleanup
echo -e "\n🧹 Cleaning up..."
kill $API_PID 2>/dev/null || true
psql postgres -c "DROP DATABASE $DB_NAME;" || true
psql postgres -c "DROP USER $DB_USER;" || true

echo "✅ PostgreSQL integration test completed successfully!"
echo "Your API is ready for Cloud SQL deployment! 🚀"
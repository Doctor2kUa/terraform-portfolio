#!/bin/bash

# Script for creating AWS Lambda deployment package

set -e  # Exit immediately if a command exits with a non-zero status

echo "🚀 Starting Lambda package creation..."

# Clean up previous build files
echo "🧹 Cleaning up old files..."
rm -rf lambda-package
rm -f lambda-deployment-package.zip

# Create a working directory for the package
echo "📁 Creating working directory..."
mkdir lambda-package

# Install dependencies into the package directory
echo "📦 Installing dependencies..."
pip install -r requirements.txt -t lambda-package/
pip install -r _system/requirements.system.txt -t lambda-package/

# Copy all project files except excluded ones
echo "📋 Copying project files..."
rsync -av --progress --exclude 'lambda-package' --exclude 'venv' --exclude '.git' ./ lambda-package/

# Create a ZIP archive of the package
echo "🗜️  Creating ZIP archive..."
cd lambda-package
zip -r ../lambda-deployment-package.zip . \
    -x "__pycache__/*" "*.pyc" "*.pyo" ".DS_Store" "venv/*" "lambda-deployment-package.zip" "lambda-package/*"
cd ..

# Remove the working directory
echo "🧹 Removing temporary working directory..."
rm -rf lambda-package

# Show size info
SIZE=$(du -h lambda-deployment-package.zip | cut -f1)
echo "✅ Package created successfully!"
echo "📊 Size: $SIZE"
echo "📁 File: lambda-deployment-package.zip"

# Check size limit (50MB for direct Lambda upload)
SIZE_BYTES=$(stat -c%s lambda-deployment-package.zip)
if [ $SIZE_BYTES -gt 52428800 ]; then
    echo "⚠️  WARNING: Size exceeds 50MB. You will need to upload via S3."
else
    echo "✅ Size is within the limit for direct Lambda upload"
fi

#!/bin/bash
# Setup script for Codespaces
# This script clones the colleagues' Robotics-project repo

echo "========================================"
echo "Setting up Objective 2 Integration"
echo "========================================"

# Navigate to workspace parent directory
cd /workspaces

# Clone colleagues' Robotics-project if not already present
if [ ! -d "Robotics-project" ]; then
    echo "Cloning Robotics-project..."
    git clone https://github.com/mahmoudmaftah/Robotics-project.git
    echo "✅ Robotics-project cloned"
else
    echo "✅ Robotics-project already exists"
fi

# Verify directory structure
echo ""
echo "Directory structure:"
ls -la /workspaces

# Install dependencies
echo ""
echo "Installing Python dependencies..."
cd /workspaces/nl2controller
pip install -q -r requirements.txt 2>/dev/null || echo "No requirements.txt in root"

cd /workspaces/nl2controller/nl2controller
if [ -f "requirements.txt" ]; then
    pip install -q -r requirements.txt
    echo "✅ Dependencies installed"
fi

echo ""
echo "========================================"
echo "✅ Setup complete!"
echo "========================================"
echo ""
echo "Directory structure should be:"
echo "/workspaces/"
echo "  ├── nl2controller/"
echo "  └── Robotics-project/"
echo ""
echo "To test integration:"
echo "  cd /workspaces/nl2controller/nl2controller"
echo "  python examples/quick_objective2_test.py"
echo ""

#!/bin/bash
# Devcontainer setup script for prime-qwen06b-demo
set -euo pipefail

echo "🚀 Setting up Prime Qwen06B Demo development environment..."

# Install uv
echo "📦 Installing uv..."
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.cargo/bin:$PATH"

# Install project dependencies
echo "📦 Installing project dependencies..."
uv sync --all-extras

# Install pre-commit hooks
echo "🔧 Setting up pre-commit hooks..."
uv run pre-commit install

# Create directories for logs and runs
echo "📁 Creating log directories..."
mkdir -p logs runs

# Set up git configuration if not already set
if ! git config --global user.name > /dev/null 2>&1; then
    echo "⚙️  Setting up git configuration..."
    git config --global user.name "Dev Container User"
    git config --global user.email "dev@example.com"
fi

# Make bin scripts executable
echo "🔧 Making bin scripts executable..."
chmod +x bin/*

# Run environment checks
echo "🔍 Running environment checks..."
uv run python -m demo.checks || echo "⚠️  Some environment checks failed (expected in container)"

echo ""
echo "🎉 Devcontainer setup completed!"
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env and configure your tokens"
echo "2. Run ./bin/prime-login to authenticate with Prime Intellect"
echo "3. Run ./bin/hf-login to authenticate with Hugging Face"
echo "4. Test with: make debug-sft"
echo ""
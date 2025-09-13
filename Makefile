# Makefile for prime-qwen06b-demo
# Prime Intellect RL/RFT demo with Qwen3-0.6B

.PHONY: help setup check test clean
.PHONY: debug-sft debug-train debug-infer debug-orch debug-rl-all
.PHONY: qwen-infer qwen-orch qwen-train
.PHONY: env-check logs-clean

# Default target
help: ## Show this help message
	@echo "Prime Qwen06B Demo - Available targets:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Quick start:"
	@echo "  make setup      # Install dependencies and setup environment"
	@echo "  make debug-sft  # Test SFT functionality"
	@echo "  make qwen-infer # Run Qwen3-0.6B inference"

## Development Setup
setup: ## Install dependencies and setup development environment
	@echo "🚀 Setting up development environment..."
	./bin/bootstrap
	uv sync --all-extras
	@if command -v pre-commit >/dev/null 2>&1 || uv run pre-commit --version >/dev/null 2>&1; then \
		echo "🔧 Installing pre-commit hooks..."; \
		uv run pre-commit install; \
	else \
		echo "⚠️  Pre-commit not available, skipping hook installation"; \
	fi
	@echo "✅ Setup complete!"

## Code Quality
check: ## Run linting, formatting, and type checks
	@echo "🔍 Running code quality checks..."
	uv run ruff check .
	uv run black --check .
	uv run pyright
	@echo "✅ All checks passed!"

format: ## Auto-fix formatting issues
	@echo "🎨 Formatting code..."
	uv run ruff --fix .
	uv run black .
	@echo "✅ Formatting complete!"

## Testing
test: ## Run test suite
	@echo "🧪 Running tests..."
	uv run pytest -q
	@echo "✅ Tests passed!"

test-verbose: ## Run tests with verbose output
	@echo "🧪 Running tests (verbose)..."
	uv run pytest -v

env-check: ## Check environment setup
	@echo "🔍 Checking environment..."
	uv run python -m demo.checks

## Debug Configurations
debug-sft: ## Run SFT debug configuration
	@echo "🧠 Running SFT debug configuration..."
	uv run sft @ configs/debug/sft.toml

debug-train: ## Run training debug configuration
	@echo "🎯 Running training debug configuration..."
	uv run trainer @ configs/debug/train.toml

debug-infer: ## Run inference debug configuration
	@echo "💭 Running inference debug configuration..."
	uv run inference @ configs/debug/infer.toml

debug-orch: ## Run orchestrator debug configuration
	@echo "🎭 Running orchestrator debug configuration..."
	uv run orchestrator @ configs/debug/orch.toml

debug-rl-all: ## Run all RL debug configurations (sequential)
	@echo "🚀 Running all RL debug configurations..."
	@echo "Starting inference server in background..."
	uv run inference @ configs/debug/infer.toml &
	@sleep 5
	@echo "Running orchestrator..."
	uv run orchestrator @ configs/debug/orch.toml &
	@sleep 5  
	@echo "Running trainer..."
	uv run trainer @ configs/debug/train.toml
	@echo "✅ All RL components completed!"

debug-rl-tmux: ## Run all RL debug configurations in tmux (if available)
	@if command -v tmux >/dev/null 2>&1; then \
		echo "🚀 Starting RL components in tmux session..."; \
		tmux new-session -d -s prime-demo; \
		tmux new-window -t prime-demo -n inference 'uv run inference @ configs/debug/infer.toml'; \
		tmux new-window -t prime-demo -n orchestrator 'sleep 3; uv run orchestrator @ configs/debug/orch.toml'; \
		tmux new-window -t prime-demo -n trainer 'sleep 5; uv run trainer @ configs/debug/train.toml'; \
		echo "✅ Started tmux session 'prime-demo' with RL components"; \
		echo "   Attach with: tmux attach -t prime-demo"; \
		echo "   Kill with: tmux kill-session -t prime-demo"; \
	else \
		echo "❌ tmux not available, use 'make debug-rl-all' instead"; \
		exit 1; \
	fi

## Qwen3-0.6B Configurations
qwen-infer: ## Run Qwen3-0.6B inference server
	@echo "🤖 Starting Qwen3-0.6B inference server..."
	@echo "Model: $(shell grep HF_MODEL_ID .env 2>/dev/null || echo 'Qwen/Qwen3-0.6B (default)')"
	uv run inference @ configs/qwen06b/infer.toml

qwen-orch: ## Run Qwen3-0.6B orchestrator  
	@echo "🎭 Running Qwen3-0.6B orchestrator..."
	@echo "Environment: $(shell grep PRIME_ENVIRONMENT_ID .env 2>/dev/null || echo 'reverse_text (default)')"
	uv run orchestrator @ configs/qwen06b/orch.toml

qwen-train: ## Run Qwen3-0.6B training
	@echo "🎯 Running Qwen3-0.6B training..."
	uv run trainer @ configs/qwen06b/train.toml

qwen-full: ## Run full Qwen3-0.6B pipeline (inference + orchestrator)
	@echo "🚀 Starting full Qwen3-0.6B pipeline..."
	@echo "Starting inference server in background..."
	uv run inference @ configs/qwen06b/infer.toml &
	@sleep 10
	@echo "Starting orchestrator..."
	uv run orchestrator @ configs/qwen06b/orch.toml

## Authentication & Setup
prime-login: ## Authenticate with Prime Intellect
	@echo "🔑 Authenticating with Prime Intellect..."
	./bin/prime-login

hf-login: ## Authenticate with Hugging Face
	@echo "🤗 Authenticating with Hugging Face..."
	./bin/hf-login

## Utilities
logs-clean: ## Clean log files
	@echo "🧹 Cleaning log files..."
	rm -rf logs/* runs/*
	@echo "✅ Logs cleaned!"

clean: logs-clean ## Clean all generated files
	@echo "🧹 Cleaning generated files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .pytest_cache/ .coverage htmlcov/ .mypy_cache/ .ruff_cache/
	@echo "✅ Clean complete!"

install-dev: ## Install development dependencies only
	@echo "📦 Installing development dependencies..."
	uv sync --group dev

config-validate: ## Validate all configuration files
	@echo "✅ Validating configuration files..."
	@for config in configs/debug/*.toml configs/qwen06b/*.toml; do \
		echo "Validating $$config..."; \
		uv run python -c "import tomli; tomli.load(open('$$config', 'rb'))"; \
	done
	@echo "✅ All configurations valid!"

status: ## Show project status
	@echo "📊 Prime Qwen06B Demo Status"
	@echo "=============================="
	@echo "Python: $(shell python3 --version 2>/dev/null || echo 'Not found')"
	@echo "uv: $(shell uv --version 2>/dev/null || echo 'Not found')"
	@echo "Git: $(shell git --version 2>/dev/null || echo 'Not found')"
	@echo ""
	@echo "Environment file: $(shell [ -f .env ] && echo '✅ Found' || echo '❌ Missing (.env.example available)')"
	@echo "Virtual environment: $(shell [ -d .venv ] && echo '✅ Active' || echo '❌ Not found')"
	@echo ""
	@echo "Recent logs:"
	@ls -la logs/ 2>/dev/null | head -5 || echo "No logs found"
	@echo ""
	@echo "Recent runs:"  
	@ls -la runs/ 2>/dev/null | head -5 || echo "No runs found"

## Documentation
docs-serve: ## Serve documentation locally (if available)
	@if [ -f docs/mkdocs.yml ]; then \
		echo "📚 Serving documentation..."; \
		uv run mkdocs serve; \
	else \
		echo "📚 No documentation server configured"; \
		echo "README.md contains all documentation"; \
	fi

## CI/CD helpers
ci-check: check test config-validate ## Run all CI checks locally
	@echo "✅ All CI checks passed!"

ci-install: ## Install dependencies for CI
	uv sync --frozen

# Environment info
.env.example:
	@echo "📝 .env.example already exists"

.env: .env.example
	@if [ ! -f .env ]; then \
		echo "📝 Creating .env from .env.example..."; \
		cp .env.example .env; \
		echo "⚠️  Please edit .env with your actual tokens"; \
	fi

# Help for specific workflows
help-debug: ## Show help for debug workflows
	@echo "🧪 Debug Workflow Help"
	@echo "====================="
	@echo ""
	@echo "1. Setup environment:"
	@echo "   make setup"
	@echo ""
	@echo "2. Test individual components:"
	@echo "   make debug-sft    # Test supervised fine-tuning"
	@echo "   make debug-infer  # Test inference server"
	@echo "   make debug-orch   # Test orchestrator"
	@echo "   make debug-train  # Test RL training"
	@echo ""
	@echo "3. Test full RL pipeline:"
	@echo "   make debug-rl-all     # Sequential execution"
	@echo "   make debug-rl-tmux    # Parallel in tmux (if available)"

help-qwen: ## Show help for Qwen3-0.6B workflows
	@echo "🤖 Qwen3-0.6B Workflow Help"
	@echo "==========================="
	@echo ""
	@echo "1. Setup authentication:"
	@echo "   make hf-login         # Authenticate with Hugging Face"
	@echo "   make prime-login      # Authenticate with Prime Intellect"
	@echo ""
	@echo "2. Configure environment:"
	@echo "   cp .env.example .env"
	@echo "   # Edit .env with your model and environment preferences"
	@echo ""
	@echo "3. Run Qwen3-0.6B components:"
	@echo "   make qwen-infer       # Start inference server"
	@echo "   make qwen-orch        # Run orchestrator"
	@echo "   make qwen-train       # Run training"
	@echo "   make qwen-full        # Full pipeline"

# Default make target
.DEFAULT_GOAL := help
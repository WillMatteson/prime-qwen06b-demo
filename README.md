# Prime Qwen06B Demo

A "Hello World" demonstration of Prime Intellect's RL/RFT stack using Qwen3-0.6B, featuring built-in debug configurations and local development without external experiment trackers.

## 🚀 Quickstart

### Prerequisites

- **Python 3.12+** (required)
- **Git** 
- **Internet connection** for downloading models and dependencies

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/prime-qwen06b-demo.git
   cd prime-qwen06b-demo
   ```

2. **Install uv and dependencies:**
   ```bash
   ./bin/bootstrap
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your tokens (optional for debug configs)
   ```

4. **Authenticate with Prime Intellect:**
   ```bash
   ./bin/prime-login
   ```

5. **Test the installation:**
   ```bash
   make debug-sft
   ```

## 🧪 Run the Official Debug Checks

The debug configurations provide a quick way to test the Prime Intellect stack with minimal resources:

```bash
# Run SFT (Supervised Fine-Tuning) debug config
uv run sft @ configs/debug/sft.toml

# Run RL training debug config  
uv run trainer @ configs/debug/train.toml

# Run inference server debug config
uv run inference @ configs/debug/infer.toml

# Run orchestrator debug config
uv run orchestrator @ configs/debug/orch.toml
```

Or use the convenient Makefile targets:

```bash
# Run individual debug components
make debug-sft
make debug-train
make debug-infer  
make debug-orch

# Run all RL components together
make debug-rl-all
```

## 🤖 Switch to Qwen3-0.6B

To use Qwen3-0.6B instead of the debug models:

1. **Set your Hugging Face model ID:**
   ```bash
   # In your .env file
   HF_MODEL_ID=Qwen/Qwen3-0.6B
   HF_TOKEN=your_hf_token_here
   ```

2. **Authenticate with Hugging Face (if needed):**
   ```bash
   ./bin/hf-login
   ```

3. **Run Qwen3-0.6B inference:**
   ```bash
   make qwen-infer
   ```

4. **Run Qwen3-0.6B orchestrator:**
   ```bash
   make qwen-orch
   ```

### Qwen3 Thinking Mode Support

Qwen3 models support "thinking" tokens (`<think>...</think>`). For RL applications:

- The configs preserve thinking content by default
- Set `preserve_thinking_tokens = true` in your config
- Ensure your reward functions handle thinking tokens appropriately

**Note:** When using Qwen3 for RL with thinking tokens, make sure your pipeline doesn't strip the thinking content during processing.

## 📊 Optional: Local JSONL Logging

This demo includes a local JSONL logging system instead of external trackers like W&B:

1. **Enable logging:**
   ```bash
   # In your .env file
   LOG_JSONL=1
   ```

2. **Logs are written to:**
   - `./runs/{timestamp}.jsonl` - Structured experiment data
   - `./logs/{timestamp}_stdout.log` - Console output
   - `./logs/{timestamp}_stderr.log` - Error output

3. **Example usage:**
   ```python
   from demo.logging import setup_logging, log_metric, log_generation
   
   logger = setup_logging("my_experiment")
   log_metric("loss", 0.5, step=100)
   log_generation("Hello", "Hi there!", metadata={"temp": 0.7})
   ```

## 🛠️ Development

### Environment Checks

Verify your environment is properly configured:

```bash
uv run python -m demo.checks
```

### Running Tests

```bash
# Run all tests
make test

# Run specific test categories
uv run pytest tests/test_smoke.py -v
```

### Code Quality

```bash
# Run linting and formatting checks
make check

# Auto-fix formatting issues
uv run ruff --fix .
uv run black .
```

### Makefile Targets

| Target | Description |
|--------|-------------|
| `make setup` | Bootstrap development environment |
| `make check` | Run linting, formatting, and type checks |
| `make test` | Run test suite |
| `make debug-sft` | Run SFT debug configuration |
| `make debug-rl-all` | Run all RL debug configurations |
| `make qwen-infer` | Run Qwen3-0.6B inference |
| `make qwen-orch` | Run Qwen3-0.6B orchestrator |

## 📁 Project Structure

```
prime-qwen06b-demo/
├── README.md              # This file
├── LICENSE                # MIT license
├── .gitignore             # Git ignore rules
├── .env.example           # Environment variable template
├── pyproject.toml         # Python project configuration
├── Makefile               # Build and development targets
├── bin/                   # Development scripts
│   ├── bootstrap          # Setup script
│   ├── prime-login        # Prime Intellect auth helper
│   └── hf-login           # Hugging Face auth helper
├── configs/               # Configuration files
│   ├── debug/             # Debug configurations
│   │   ├── sft.toml       # SFT debug config
│   │   ├── train.toml     # Training debug config
│   │   ├── infer.toml     # Inference debug config
│   │   └── orch.toml      # Orchestrator debug config
│   └── qwen06b/           # Qwen3-0.6B configurations
│       ├── infer.toml     # Qwen inference config
│       ├── orch.toml      # Qwen orchestrator config
│       └── train.toml     # Qwen training config
├── src/demo/              # Python package
│   ├── __init__.py        # Package initialization
│   ├── checks.py          # Environment validation
│   └── logging.py         # Local JSONL logger
├── tests/                 # Test suite
│   └── test_smoke.py      # Smoke tests
├── .github/               # GitHub workflows and templates
├── .devcontainer/         # VS Code dev container
└── logs/                  # Generated log files
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `HF_MODEL_ID` | Hugging Face model ID | No (defaults to Qwen/Qwen3-0.6B) |
| `HF_TOKEN` | Hugging Face access token | No (but recommended) |
| `PRIME_API_KEY` | Prime Intellect API key | Yes for Prime features |
| `PRIME_ENVIRONMENT_ID` | Prime environment ID | Yes for custom environments |
| `LOG_JSONL` | Enable local JSONL logging | No (defaults to disabled) |

### Configuration Files

All configuration files use TOML format:

- **Debug configs**: Minimal settings for testing functionality
- **Qwen06b configs**: Production-ready settings for Qwen3-0.6B
- **Environment variables**: Use `${env:VAR_NAME:default}` syntax

## 🔒 Security Notes

**⚠️ IMPORTANT: Never commit secrets to git!**

- All sensitive tokens should go in `.env` (which is gitignored)
- Use `.env.example` as a template
- The CI/CD pipeline scans for accidentally committed secrets
- See `.secrets.baseline` for secret detection configuration

## 🏃‍♂️ Prime Intellect Environments

To use Prime Intellect environments:

1. **List available environments:**
   ```bash
   uv run prime env list
   ```

2. **Get environment info:**
   ```bash
   uv run prime env info <owner>/<environment>
   ```

3. **Install environment:**
   ```bash
   uv run prime env install <owner>/<environment>
   ```

4. **Update your config:**
   ```toml
   [environment]
   id = "your-owner/your-environment"
   ```

## 📚 Documentation and Resources

- **Prime Intellect Documentation**: [https://docs.primeintellect.ai/](https://docs.primeintellect.ai/)
- **Qwen3 Model Card**: [https://huggingface.co/Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B)
- **uv Documentation**: [https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Run the test suite: `make test`
5. Run code quality checks: `make check`
6. Commit your changes: `git commit -m "Description"`
7. Push to your fork: `git push origin feature-name`
8. Create a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

**Issue: `prime-cli not found`**
```bash
# Solution: Install Prime CLI
uv add prime-intellect-cli
# or run bootstrap again
./bin/bootstrap
```

**Issue: `flash_attn import failed`**
```bash
# Solution: This is expected on CPU-only systems
# flash-attn is optional for CPU inference
```

**Issue: Environment checks failing**
```bash
# Solution: Run bootstrap to install missing dependencies
./bin/bootstrap

# Check specific issues
uv run python -m demo.checks
```

**Issue: CUDA out of memory**
```bash
# Solution: Use smaller batch sizes in your configs
# Edit the relevant .toml file:
[training]
per_device_train_batch_size = 1
gradient_accumulation_steps = 8
```

### Getting Help

- **Issues**: [GitHub Issues](https://github.com/your-username/prime-qwen06b-demo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/prime-qwen06b-demo/discussions)
- **Prime Intellect Support**: [Prime Intellect Documentation](https://docs.primeintellect.ai/)

## 🏆 Acceptance Criteria

This demo meets the following criteria:

- ✅ `make setup && make debug-sft` succeeds on fresh Python 3.12 machine
- ✅ `make debug-rl-all` runs without error on debug configs  
- ✅ `make qwen-infer` streams tokens from Qwen3-0.6B
- ✅ CI passes (lint, typecheck, tests)
- ✅ README provides copy-paste commands and links to official docs
- ✅ Zero secrets in git, clean DX, green CI on first commit
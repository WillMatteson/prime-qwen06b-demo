"""
Environment checks for prime-qwen06b-demo

This module provides functions to verify that the environment
is properly set up for running the demo.
"""

import subprocess
import sys


def check_python_version() -> tuple[bool, str]:
    """Check if Python version is 3.12+"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 12:
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    else:
        return (
            False,
            f"Python {version.major}.{version.minor}.{version.micro} (requires 3.12+)",
        )


def check_flash_attn_import() -> tuple[bool, str]:
    """Check if flash_attn can be imported"""
    try:
        import flash_attn

        version = getattr(flash_attn, "__version__", "unknown")
        return True, f"flash_attn {version}"
    except ImportError as e:
        return False, f"flash_attn import failed: {e}"
    except Exception as e:
        return False, f"flash_attn error: {e}"


def check_prime_cli_version() -> tuple[bool, str]:
    """Check Prime Intellect CLI version"""
    try:
        # Try to get version using the CLI command
        result = subprocess.run(
            ["prime", "--version"], capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            version = result.stdout.strip()
            return True, f"prime-cli {version}"
        else:
            return False, f"prime-cli command failed: {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return False, "prime-cli command timeout"
    except FileNotFoundError:
        # Try to import the package directly
        try:
            import prime_intellect_cli

            version = getattr(prime_intellect_cli, "__version__", "unknown")
            return True, f"prime-intellect-cli {version} (package only)"
        except ImportError:
            return (
                False,
                "prime-cli not found (install with: uv add prime-intellect-cli)",
            )
    except Exception as e:
        return False, f"prime-cli check error: {e}"


def check_torch_import() -> tuple[bool, str]:
    """Check if PyTorch can be imported and detect device"""
    try:
        import torch

        version = torch.__version__

        # Check for CUDA availability
        if torch.cuda.is_available():
            device_info = (
                f"CUDA {torch.version.cuda}, {torch.cuda.device_count()} GPU(s)"
            )
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            device_info = "MPS (Apple Silicon)"
        else:
            device_info = "CPU only"

        return True, f"torch {version} ({device_info})"
    except ImportError as e:
        return False, f"torch import failed: {e}"
    except Exception as e:
        return False, f"torch error: {e}"


def check_transformers_import() -> tuple[bool, str]:
    """Check if transformers library can be imported"""
    try:
        import transformers

        version = transformers.__version__
        return True, f"transformers {version}"
    except ImportError as e:
        return False, f"transformers import failed: {e}"
    except Exception as e:
        return False, f"transformers error: {e}"


def check_huggingface_hub() -> tuple[bool, str]:
    """Check Hugging Face Hub authentication"""
    try:
        from huggingface_hub import HfApi

        api = HfApi()

        # Try to get user info (this will fail if not authenticated)
        user_info = api.whoami()
        username = user_info.get("name", "unknown")
        return True, f"HF Hub authenticated as {username}"
    except Exception as e:
        return False, f"HF Hub not authenticated: {e}"


def run_all_checks() -> dict[str, tuple[bool, str]]:
    """Run all environment checks"""
    checks = {
        "Python Version": check_python_version(),
        "PyTorch": check_torch_import(),
        "Transformers": check_transformers_import(),
        "Flash Attention": check_flash_attn_import(),
        "Prime CLI": check_prime_cli_version(),
        "HuggingFace Hub": check_huggingface_hub(),
    }
    return checks


def print_check_results(checks: dict[str, tuple[bool, str]] | None = None) -> None:
    """Print formatted check results"""
    if checks is None:
        checks = run_all_checks()

    print("🔍 Environment Checks")
    print("=" * 50)

    for name, (success, message) in checks.items():
        status = "✅" if success else "❌"
        print(f"{status} {name:<20} {message}")

    print()

    failed_checks = [name for name, (success, _) in checks.items() if not success]
    if failed_checks:
        print(f"⚠️  {len(failed_checks)} check(s) failed:")
        for name in failed_checks:
            print(f"   - {name}")
        print()
        print("💡 Next steps:")
        print("   - Run ./bin/bootstrap to install missing dependencies")
        print("   - Run ./bin/prime-login to authenticate with Prime Intellect")
        print("   - Run ./bin/hf-login to authenticate with Hugging Face")
    else:
        print("🎉 All checks passed! Environment is ready.")


def main():
    """CLI entry point for environment checks"""
    print_check_results()


if __name__ == "__main__":
    main()

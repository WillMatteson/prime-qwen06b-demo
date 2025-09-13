"""
Smoke tests for prime-qwen06b-demo

These tests verify basic functionality without requiring
external dependencies or authentication.
"""

import os
import sys
from pathlib import Path

import pytest

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestConfigFiles:
    """Test that configuration files parse correctly"""

    @pytest.fixture
    def config_dir(self):
        """Get the configs directory path"""
        return Path(__file__).parent.parent / "configs"

    def test_debug_configs_exist(self, config_dir):
        """Test that debug config files exist"""
        debug_dir = config_dir / "debug"
        assert debug_dir.exists(), "Debug configs directory should exist"

        expected_files = ["sft.toml", "train.toml", "infer.toml", "orch.toml"]
        for filename in expected_files:
            config_file = debug_dir / filename
            assert config_file.exists(), f"Debug config {filename} should exist"

    def test_qwen06b_configs_exist(self, config_dir):
        """Test that qwen06b config files exist"""
        qwen_dir = config_dir / "qwen06b"
        assert qwen_dir.exists(), "Qwen06b configs directory should exist"

        expected_files = ["infer.toml", "orch.toml", "train.toml"]
        for filename in expected_files:
            config_file = qwen_dir / filename
            assert config_file.exists(), f"Qwen06b config {filename} should exist"

    def test_debug_configs_parse(self, config_dir):
        """Test that debug config files parse as valid TOML"""
        try:
            import tomli
        except ImportError:
            import tomllib as tomli

        debug_dir = config_dir / "debug"
        for config_file in debug_dir.glob("*.toml"):
            with open(config_file, "rb") as f:
                try:
                    config = tomli.load(f)
                    assert isinstance(
                        config, dict
                    ), f"Config {config_file.name} should parse to dict"
                    assert (
                        len(config) > 0
                    ), f"Config {config_file.name} should not be empty"
                except Exception as e:
                    pytest.fail(f"Failed to parse {config_file.name}: {e}")

    def test_qwen06b_configs_parse(self, config_dir):
        """Test that qwen06b config files parse as valid TOML"""
        try:
            import tomli
        except ImportError:
            import tomllib as tomli

        qwen_dir = config_dir / "qwen06b"
        for config_file in qwen_dir.glob("*.toml"):
            with open(config_file, "rb") as f:
                try:
                    config = tomli.load(f)
                    assert isinstance(
                        config, dict
                    ), f"Config {config_file.name} should parse to dict"
                    assert (
                        len(config) > 0
                    ), f"Config {config_file.name} should not be empty"
                except Exception as e:
                    pytest.fail(f"Failed to parse {config_file.name}: {e}")

    def test_debug_configs_have_required_sections(self, config_dir):
        """Test that debug configs have expected sections"""
        try:
            import tomli
        except ImportError:
            import tomllib as tomli

        debug_dir = config_dir / "debug"

        # Test SFT config
        sft_path = debug_dir / "sft.toml"
        with open(sft_path, "rb") as f:
            sft_config = tomli.load(f)
            assert "model" in sft_config, "SFT config should have model section"
            assert "training" in sft_config, "SFT config should have training section"

        # Test inference config
        infer_path = debug_dir / "infer.toml"
        with open(infer_path, "rb") as f:
            infer_config = tomli.load(f)
            assert "model" in infer_config, "Inference config should have model section"
            assert (
                "generation" in infer_config
            ), "Inference config should have generation section"

        # Test orchestrator config
        orch_path = debug_dir / "orch.toml"
        with open(orch_path, "rb") as f:
            orch_config = tomli.load(f)
            assert (
                "environment" in orch_config
            ), "Orchestrator config should have environment section"

        # Test training config
        train_path = debug_dir / "train.toml"
        with open(train_path, "rb") as f:
            train_config = tomli.load(f)
            assert "model" in train_config, "Training config should have model section"
            assert (
                "training" in train_config
            ), "Training config should have training section"


class TestCLIEntrypoints:
    """Test that CLI entrypoints are accessible"""

    def test_prime_cli_commands_defined(self):
        """Test that prime CLI commands are defined in pyproject.toml"""
        try:
            import tomli
        except ImportError:
            import tomllib as tomli

        pyproject_path = Path(__file__).parent.parent / "pyproject.toml"
        with open(pyproject_path, "rb") as f:
            pyproject = tomli.load(f)

        scripts = pyproject.get("project", {}).get("scripts", {})
        expected_commands = ["sft", "trainer", "inference", "orchestrator"]

        for command in expected_commands:
            assert (
                command in scripts
            ), f"Command '{command}' should be defined in pyproject.toml scripts"

    def test_bin_scripts_exist(self):
        """Test that bin scripts exist and are executable"""
        bin_dir = Path(__file__).parent.parent / "bin"
        assert bin_dir.exists(), "Bin directory should exist"

        expected_scripts = ["bootstrap", "prime-login", "hf-login"]
        for script_name in expected_scripts:
            script_path = bin_dir / script_name
            assert script_path.exists(), f"Script {script_name} should exist"
            assert os.access(
                script_path, os.X_OK
            ), f"Script {script_name} should be executable"

    def test_bin_scripts_are_bash(self):
        """Test that bin scripts are valid bash scripts"""
        bin_dir = Path(__file__).parent.parent / "bin"

        for script_path in bin_dir.glob("*"):
            if script_path.is_file():
                with open(script_path) as f:
                    first_line = f.readline().strip()
                    assert first_line.startswith(
                        "#!/bin/bash"
                    ), f"Script {script_path.name} should start with #!/bin/bash shebang"


class TestDemoPackage:
    """Test demo package imports and functionality"""

    def test_demo_package_imports(self):
        """Test that demo package and modules can be imported"""
        # These imports should not raise exceptions
        import demo
        import demo.checks
        import demo.logging

        # Check that expected functions/classes exist
        assert hasattr(
            demo.checks, "run_all_checks"
        ), "demo.checks should have run_all_checks function"
        assert hasattr(
            demo.checks, "print_check_results"
        ), "demo.checks should have print_check_results function"
        assert hasattr(
            demo.logging, "JSONLLogger"
        ), "demo.logging should have JSONLLogger class"
        assert hasattr(
            demo.logging, "get_logger"
        ), "demo.logging should have get_logger function"

    def test_checks_module_functions(self):
        """Test that checks module functions are callable"""
        from demo.checks import check_python_version, run_all_checks

        # These should be callable without raising exceptions
        python_check = check_python_version()
        assert isinstance(
            python_check, tuple
        ), "check_python_version should return tuple"
        assert len(python_check) == 2, "check_python_version should return (bool, str)"
        assert isinstance(python_check[0], bool), "First element should be bool"
        assert isinstance(python_check[1], str), "Second element should be str"

        # run_all_checks should return a dict
        all_checks = run_all_checks()
        assert isinstance(all_checks, dict), "run_all_checks should return dict"
        assert len(all_checks) > 0, "run_all_checks should return non-empty dict"

    def test_logging_module_basic_functionality(self):
        """Test basic logging functionality"""
        from demo.logging import JSONLLogger

        # Test creating logger (disabled by default in tests)
        logger = JSONLLogger(run_name="test_run", enabled=False)
        assert logger is not None, "Should be able to create JSONLLogger"

        # Test logging methods don't crash when disabled
        logger.log_metric("test_metric", 1.0)
        logger.log_hyperparameters({"lr": 0.001})
        logger.finish()


class TestProjectStructure:
    """Test overall project structure"""

    def test_required_files_exist(self):
        """Test that required project files exist"""
        project_root = Path(__file__).parent.parent

        required_files = [
            "pyproject.toml",
            "README.md",
            "LICENSE",
            ".gitignore",
            ".env.example",
            "Makefile",
        ]

        for filename in required_files:
            file_path = project_root / filename
            assert file_path.exists(), f"Required file {filename} should exist"

    def test_required_directories_exist(self):
        """Test that required directories exist"""
        project_root = Path(__file__).parent.parent

        required_dirs = [
            "src/demo",
            "tests",
            "configs/debug",
            "configs/qwen06b",
            "bin",
            ".github/workflows",
            ".devcontainer",
        ]

        for dirname in required_dirs:
            dir_path = project_root / dirname
            assert dir_path.exists(), f"Required directory {dirname} should exist"
            assert dir_path.is_dir(), f"{dirname} should be a directory"


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v"])

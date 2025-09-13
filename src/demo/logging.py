"""
Simple local JSONL logging for prime-qwen06b-demo

This module provides a lightweight logging system that writes to local
JSONL files instead of external experiment trackers like W&B.
"""

import json
import os
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any


class JSONLLogger:
    """Simple JSONL logger for experiments and runs"""

    def __init__(
        self,
        run_name: str | None = None,
        output_dir: str | Path = "./runs",
        logs_dir: str | Path = "./logs",
        enabled: bool | None = None,
    ):
        """
        Initialize JSONL logger

        Args:
            run_name: Name of the run (auto-generated if None)
            output_dir: Directory for JSONL files
            logs_dir: Directory for stdout/stderr logs
            enabled: Whether logging is enabled (checks LOG_JSONL env var if None)
        """
        self.enabled = enabled if enabled is not None else self._check_enabled()

        if not self.enabled:
            return

        # Setup directories
        self.output_dir = Path(output_dir)
        self.logs_dir = Path(logs_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)

        # Generate run name if not provided
        if run_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            run_name = f"run_{timestamp}"

        self.run_name = run_name
        self.start_time = time.time()

        # Setup file paths
        self.jsonl_path = self.output_dir / f"{self.run_name}.jsonl"
        self.stdout_path = self.logs_dir / f"{self.run_name}_stdout.log"
        self.stderr_path = self.logs_dir / f"{self.run_name}_stderr.log"

        # Initialize run metadata
        self._log_event(
            "run_start",
            {
                "run_name": self.run_name,
                "start_time": datetime.fromtimestamp(self.start_time).isoformat(),
                "pid": os.getpid(),
                "python_version": sys.version,
                "working_directory": str(Path.cwd()),
            },
        )

    def _check_enabled(self) -> bool:
        """Check if logging should be enabled based on environment"""
        return os.getenv("LOG_JSONL", "0").lower() in ("1", "true", "yes", "on")

    def _log_event(self, event_type: str, data: dict[str, Any]) -> None:
        """Log an event to the JSONL file"""
        if not self.enabled:
            return

        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "elapsed_time": time.time() - self.start_time,
            **data,
        }

        with open(self.jsonl_path, "a") as f:
            json.dump(event, f)
            f.write("\n")

    def log_metric(
        self, name: str, value: int | float, step: int | None = None
    ) -> None:
        """Log a metric value"""
        data = {"metric_name": name, "value": value}
        if step is not None:
            data["step"] = step
        self._log_event("metric", data)

    def log_hyperparameters(self, hparams: dict[str, Any]) -> None:
        """Log hyperparameters"""
        self._log_event("hyperparameters", {"hparams": hparams})

    def log_config(self, config: dict[str, Any]) -> None:
        """Log configuration"""
        self._log_event("config", {"config": config})

    def log_generation(
        self, prompt: str, response: str, metadata: dict[str, Any] | None = None
    ) -> None:
        """Log a generation (prompt + response)"""
        data = {
            "prompt": prompt,
            "response": response,
            "prompt_length": len(prompt),
            "response_length": len(response),
        }
        if metadata:
            data["metadata"] = metadata
        self._log_event("generation", data)

    def log_reward(
        self, reward: float, episode: int | None = None, step: int | None = None
    ) -> None:
        """Log a reward value"""
        data = {"reward": reward}
        if episode is not None:
            data["episode"] = episode
        if step is not None:
            data["step"] = step
        self._log_event("reward", data)

    def log_episode_end(self, episode: int, total_reward: float, length: int) -> None:
        """Log end of an episode"""
        self._log_event(
            "episode_end",
            {
                "episode": episode,
                "total_reward": total_reward,
                "episode_length": length,
            },
        )

    def log_checkpoint(
        self, checkpoint_path: str, metrics: dict[str, float] | None = None
    ) -> None:
        """Log a model checkpoint"""
        data = {"checkpoint_path": checkpoint_path}
        if metrics:
            data["metrics"] = metrics
        self._log_event("checkpoint", data)

    def log_error(self, error: Exception, context: str | None = None) -> None:
        """Log an error"""
        data = {
            "error_type": type(error).__name__,
            "error_message": str(error),
        }
        if context:
            data["context"] = context
        self._log_event("error", data)

    def finish(self) -> None:
        """Mark the run as finished"""
        if not self.enabled:
            return

        end_time = time.time()
        self._log_event(
            "run_end",
            {
                "end_time": datetime.fromtimestamp(end_time).isoformat(),
                "total_duration": end_time - self.start_time,
            },
        )

    @contextmanager
    def capture_stdout(self):
        """Context manager to capture stdout to log file"""
        if not self.enabled:
            yield
            return

        original_stdout = sys.stdout
        try:
            with open(self.stdout_path, "a") as f:
                sys.stdout = f
                yield
        finally:
            sys.stdout = original_stdout

    @contextmanager
    def capture_stderr(self):
        """Context manager to capture stderr to log file"""
        if not self.enabled:
            yield
            return

        original_stderr = sys.stderr
        try:
            with open(self.stderr_path, "a") as f:
                sys.stderr = f
                yield
        finally:
            sys.stderr = original_stderr

    @contextmanager
    def capture_output(self):
        """Context manager to capture both stdout and stderr"""
        if not self.enabled:
            yield
            return

        with self.capture_stdout(), self.capture_stderr():
            yield


# Global logger instance
_default_logger: JSONLLogger | None = None


def get_logger(run_name: str | None = None, **kwargs) -> JSONLLogger:
    """Get or create a global logger instance"""
    global _default_logger
    if _default_logger is None:
        _default_logger = JSONLLogger(run_name=run_name, **kwargs)
    return _default_logger


def log_metric(name: str, value: int | float, step: int | None = None) -> None:
    """Log a metric using the default logger"""
    get_logger().log_metric(name, value, step)


def log_hyperparameters(hparams: dict[str, Any]) -> None:
    """Log hyperparameters using the default logger"""
    get_logger().log_hyperparameters(hparams)


def log_config(config: dict[str, Any]) -> None:
    """Log configuration using the default logger"""
    get_logger().log_config(config)


def log_generation(
    prompt: str, response: str, metadata: dict[str, Any] | None = None
) -> None:
    """Log a generation using the default logger"""
    get_logger().log_generation(prompt, response, metadata)


def log_reward(
    reward: float, episode: int | None = None, step: int | None = None
) -> None:
    """Log a reward using the default logger"""
    get_logger().log_reward(reward, episode, step)


def finish_logging() -> None:
    """Finish logging using the default logger"""
    global _default_logger
    if _default_logger:
        _default_logger.finish()
        _default_logger = None


def setup_logging(run_name: str | None = None, **kwargs) -> JSONLLogger:
    """Setup logging and return logger instance"""
    global _default_logger
    _default_logger = JSONLLogger(run_name=run_name, **kwargs)
    return _default_logger


if __name__ == "__main__":
    # Demo usage
    logger = JSONLLogger("demo_run")

    logger.log_hyperparameters(
        {"learning_rate": 0.001, "batch_size": 32, "model": "qwen3-0.6b"}
    )

    # Simulate some training
    for step in range(5):
        logger.log_metric("loss", 1.0 / (step + 1), step=step)
        logger.log_metric("accuracy", step * 0.2, step=step)

    logger.log_generation(
        prompt="Hello, how are you?",
        response="I'm doing well, thank you!",
        metadata={"temperature": 0.7},
    )

    logger.finish()
    print(f"Demo logging complete. Check {logger.jsonl_path}")

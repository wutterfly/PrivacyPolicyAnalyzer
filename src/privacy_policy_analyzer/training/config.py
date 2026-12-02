"""Hyperparameters of a training run."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal


@dataclass(frozen=True)
class TrainingConfig:
    """Everything that influences a run besides the data split, the model and the task."""

    seed: int = 42
    epochs: int = 10
    learning_rate: float = 5e-5
    batch_size: int = 16
    grad_accum_steps: int = 2
    eval_batch_size: int = 32
    weight_decay: float = 0.01
    warmup_ratio: float = 0.1
    max_length: int = 512
    oversampling: float | None = None
    oversampling_max_copies: int | None = 5
    precision: Literal["auto", "fp32", "fp16", "bf16"] = "auto"
    optim: str = "adamw_torch"
    deterministic: bool = True
    num_workers: int = 0

    def to_dict(self) -> dict:
        return asdict(self)

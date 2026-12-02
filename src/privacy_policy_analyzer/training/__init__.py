"""Fine-tuning of the scope / topic / content classifiers.

    python -m privacy_policy_analyzer.training --data DIR --schema FILE --out DIR \\
        --models distilbert-base-uncased [--tasks scope topic content:UserRights] [--dry-run]
"""

from privacy_policy_analyzer.training.config import TrainingConfig
from privacy_policy_analyzer.training.data import (
    LabelSchema,
    Task,
    label_distribution,
    read_annotation_schema,
)
from privacy_policy_analyzer.training.experiment import run_experiment
from privacy_policy_analyzer.training.split import (
    Corpus,
    DataSplit,
    load_corpus,
    make_split,
    prepare_split,
)

__all__ = [
    "Corpus",
    "DataSplit",
    "LabelSchema",
    "Task",
    "TrainResult",
    "TrainingConfig",
    "label_distribution",
    "load_corpus",
    "make_split",
    "prepare_split",
    "read_annotation_schema",
    "run_experiment",
    "train",
]


def __getattr__(name: str):
    if name in ("train", "TrainResult"):
        from privacy_policy_analyzer.training import trainer

        return getattr(trainer, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

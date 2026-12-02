import logging
import os
import random

import numpy as np


def set_global_seed(seed: int, deterministic: bool = False):
    """Seed every random number generator the training touches."""
    import torch

    os.environ["PYTHONHASHSEED"] = str(seed)
    if deterministic:
        os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if deterministic:
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        torch.use_deterministic_algorithms(True, warn_only=True)
        torch.backends.cuda.enable_flash_sdp(False)
        torch.backends.cuda.enable_mem_efficient_sdp(False)


DEBERTA_MODELS = ("deberta-v3", "deberta-v2")


def get_optimal_precision(model_name: str):
    """
    Determine optimal precision with detailed GPU information.
    """
    import torch

    if not torch.cuda.is_available():
        return {"precision": {}, "info": "No CUDA available"}

    device_name = torch.cuda.get_device_name(0)
    device_capability = torch.cuda.get_device_capability(0)
    major, minor = device_capability

    info = f"GPU: {device_name} (compute capability {major}.{minor})"

    is_deberta = any(m in model_name.lower() for m in DEBERTA_MODELS)
    if is_deberta:
        if major >= 8:
            return {
                "precision": {"bf16": True},
                "optim": "adamw_bnb_8bit",
                "info": f"{info} - DeBERTa-v3: BF16 (fp16 unstable for this arch)",
            }
        else:
            return {
                "precision": {},
                "optim": "adamw_bnb_8bit",
                "info": f"{info} - DeBERTa-v3: FP32 forced (fp16 broken, bf16 unavailable)",
            }

    if major >= 8:
        return {
            "precision": {"bf16": True},
            "optim": "adamw_bnb_8bit",
            "info": f"{info} - Using BF16 (better numeric stability) & AdamW with 8-bit state",
        }

    elif major >= 7:
        return {
            "precision": {"fp16": True},
            "optim": "paged_adamw_32bit",
            "info": f"{info} - Using FP16 & AdamW with 32-bit state",
        }

    else:
        return {
            "precision": {},
            "optim": "adamw_torch",
            "info": f"{info} - Using FP32 (mixed precision not recommended) & AdamW with PyTorch optimizers",
        }


def disable_logging():
    """Disable logging from transformers and datasets libraries."""
    from datasets.utils import disable_progress_bar
    from transformers.utils import logging as hf_logging

    disable_progress_bar()
    os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "true"
    os.environ["TRANSFORMERS_VERBOSITY"] = "error"
    os.environ["HF_DATASETS_NO_ADVISORY_WARNINGS"] = "true"
    os.environ["HF_DATASETS_DISABLE_PROGRESS_BAR"] = "true"

    hf_logging.set_verbosity_error()
    hf_logging.disable_progress_bar()
    logging.getLogger("transformers").setLevel(logging.ERROR)
    logging.getLogger("transformers.trainer").setLevel(logging.ERROR)
    logging.getLogger("datasets").setLevel(logging.ERROR)
    logging.getLogger("httpx").setLevel(logging.ERROR)
    logging.getLogger("httpcore").setLevel(logging.ERROR)

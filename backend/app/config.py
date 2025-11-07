import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    """Application configuration with environment overrides."""

    planner_model: str = os.getenv("BS_PLANNER_MODEL", "t5-small")
    torch_device: str = os.getenv("TORCH_DEVICE", "cpu")
    simulation_seed: int = int(os.getenv("BS_SIMULATION_SEED", "42"))
    volunteer_pool_size: int = int(os.getenv("BS_VOLUNTEER_POOL_SIZE", "24"))


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor."""

    return Settings()

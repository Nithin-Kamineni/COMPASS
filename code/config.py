# config.py
from dataclasses import dataclass, field

@dataclass
class Config:
    # Paths
    file_path: str = "data"
    
    # MILP parameters
    K: int = 100
    time_constant: float = 2.0
    
    # File range
    start_index: int = 15
    end_index: int = 16  # exclusive

    INCLUDE_FILES = {}
    
    # Target memory per file
    target_M_map: dict = field(default_factory=lambda: {
        "c17.txt": 30,
        "c432.txt": 40,
        # etc.
    })
    default_target_M: int = 10
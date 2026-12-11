from dataclasses import dataclass
from typing import Dict
import json
import os
from pathlib import Path

@dataclass
class EditorConfig:
    command: str
    file_associations: Dict[str, str]
    uti_associations: Dict[str, str]


def load_config(path: Path) -> EditorConfig:
    raw = json.loads(path.read_text(encoding="utf-8"))
    command = raw.get("command")
    if (
        not isinstance(command, str)
        or not Path(command).is_absolute()
        or "\0" in command
        or not Path(command).is_file()
        or not os.access(command, os.X_OK)
    ):
        raise ValueError("Set command to the absolute path of an executable editor.")

    file_associations = raw.get("file_associations", {})
    uti_associations = raw.get("uti_associations", {})
    if not isinstance(file_associations, dict):
        raise ValueError("file_associations must be a JSON object.")
    if not isinstance(uti_associations, dict):
        raise ValueError("uti_associations must be a JSON object.")

    return EditorConfig(
        command=command,
        file_associations={
            ext.lower(): icon
            for ext, icon in file_associations.items()
        },
        uti_associations=uti_associations,
    )

from pathlib import Path
from typing import Dict, List, Optional
from enum import Enum
from dataclasses import dataclass


class KnowledgeCategory(str, Enum):
    CHORD_PROGRESSIONS = "chord_progressions"
    SCALES = "scales"
    SONGS = "songs"
    THEORY = "theory"
    TECHNIQUES = "techniques"
    INSTRUMENTS = "instruments"


@dataclass
class KnowledgeFileConfig:
    category: KnowledgeCategory
    subdirectory: str
    filename_pattern: str
    key_in_json: str
    document_type: str
    
    def matches_file(self, file_path: Path) -> bool:
        return file_path.match(self.filename_pattern)


KNOWLEDGE_CONFIGS: List[KnowledgeFileConfig] = [
    KnowledgeFileConfig(
        category=KnowledgeCategory.CHORD_PROGRESSIONS,
        subdirectory="chord_progressions",
        filename_pattern="*.json",
        key_in_json="progressions",
        document_type="progression"
    ),
    KnowledgeFileConfig(
        category=KnowledgeCategory.SCALES,
        subdirectory="scales",
        filename_pattern="*.json",
        key_in_json="scales",
        document_type="scale"
    ),
    KnowledgeFileConfig(
        category=KnowledgeCategory.SONGS,
        subdirectory="songs",
        filename_pattern="*.json",
        key_in_json="songs",
        document_type="song"
    ),
    KnowledgeFileConfig(
        category=KnowledgeCategory.THEORY,
        subdirectory="theory",
        filename_pattern="*.json",
        key_in_json="concepts",
        document_type="theory"
    ),
]


def find_knowledge_files(base_path: Path) -> Dict[KnowledgeCategory, List[Path]]:
    found_files: Dict[KnowledgeCategory, List[Path]] = {
        category: [] for category in KnowledgeCategory
    }
    if not base_path.exists():
        return found_files
    for config in KNOWLEDGE_CONFIGS:
        category_dir = base_path / config.subdirectory
        if not category_dir.exists():
            continue
        for file_path in category_dir.glob(config.filename_pattern):
            if file_path.is_file() and file_path.suffix == ".json":
                found_files[config.category].append(file_path)
    return found_files


def get_config_for_file(file_path: Path) -> Optional[KnowledgeFileConfig]:
    parent_dir = file_path.parent.name
    for config in KNOWLEDGE_CONFIGS:
        if config.subdirectory == parent_dir and config.matches_file(file_path):
            return config
    return None


def get_all_knowledge_paths(base_path: Path) -> Dict[str, List[str]]:
    found_files = find_knowledge_files(base_path)
    result = {}
    for category, files in found_files.items():
        if files:
            result[category.value] = [str(f.relative_to(base_path)) for f in files]
    return result

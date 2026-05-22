from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


def find_project_root(start: Path | None = None) -> Path:
    """Find the project root by walking up to 00mgmt/01steps/02raw_data."""
    cur = (start or Path.cwd()).resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "00mgmt").exists() and (candidate / "01steps").exists():
            return candidate
    raise RuntimeError(f"Cannot find project root from {cur}")


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @classmethod
    def discover(cls, start: Path | None = None) -> "ProjectPaths":
        return cls(find_project_root(start))

    @property
    def raw_official_lists(self) -> Path:
        return self.root / "02raw_data" / "raw" / "official_lists" / "市委书记市长名单" / "分省"

    @property
    def raw_biographies(self) -> Path:
        return self.root / "02raw_data" / "raw" / "biographies" / "百度百科履历文本" / "分省"

    @property
    def schema_md(self) -> Path:
        return self.root / "00mgmt" / "final_excel_schema.md"

    @property
    def final_output(self) -> Path:
        return self.root / "06final_output"

    def step_results(self, step_dir: str, province: str, city: str) -> Path:
        return self.root / "01steps" / step_dir / "results" / province / city

    def step_prompt(self, step_dir: str, prompt_name: str) -> Path:
        return self.root / "01steps" / step_dir / "prompts" / prompt_name


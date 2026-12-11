from pathlib import Path


def load_script(file_path: str | Path) -> str:
    path = Path(file_path)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")


def save_script(file_path: str | Path, content: str) -> None:
    Path(file_path).write_text(content, encoding="utf-8")

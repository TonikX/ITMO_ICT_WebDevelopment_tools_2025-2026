import importlib
import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import select


def _load_common(tmp_path: Path):
    module_name = "task2.common"
    if module_name in sys.modules:
        return sys.modules[module_name]

    os.environ["LR2_DATABASE_URL"] = f"sqlite+pysqlite:///{tmp_path / 'parser.sqlite3'}"
    os.environ.setdefault("JWT_SECRET_KEY", "test_secret_with_enough_length_for_labs")
    return importlib.import_module(module_name)


def test_extract_title_from_html(tmp_path: Path) -> None:
    common = _load_common(tmp_path)

    title = common.extract_title("<html><head><title>  Test   page </title></head></html>")

    assert title == "Test page"


def test_parse_and_save_updates_existing_page(tmp_path: Path) -> None:
    common = _load_common(tmp_path)
    common.init_database()
    url = (Path(__file__).resolve().parents[1] / "task2" / "sample_pages" / "bank_deposits.html").as_uri()

    first = common.parse_and_save(url, "threading")
    second = common.parse_and_save(url, "threading")

    assert first.page_id == second.page_id
    assert first.title == "Сравнение вкладов: ставки и сроки"

    with common.SessionLocal() as session:
        rows = list(session.scalars(select(common.ParsedPage)))

    assert len(rows) == 1
    assert rows[0].approach == "threading"


def test_parser_scripts_save_pages_with_all_approaches(tmp_path: Path) -> None:
    lr2_dir = Path(__file__).resolve().parents[1]
    task2_dir = lr2_dir / "task2"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(lr2_dir)
    env["LR2_DATABASE_URL"] = f"sqlite+pysqlite:///{tmp_path / 'scripts.sqlite3'}"
    env.setdefault("JWT_SECRET_KEY", "test_secret_with_enough_length_for_labs")

    scripts = [
        "threading_parser.py",
        "multiprocessing_parser.py",
        "async_parser.py",
    ]

    for script in scripts:
        completed = subprocess.run(
            [sys.executable, script, "--workers", "2"],
            cwd=task2_dir,
            env=env,
            check=True,
            capture_output=True,
            text=True,
        )
        assert "saved=3" in completed.stdout
        assert "errors=0" in completed.stdout

from pathlib import Path
import json
from typing import Dict, Any

DATA_DIR = Path("data")
USERS_FILE = DATA_DIR / "users.json"


def _ensure_files_exist() -> None:
    """Crée le dossier data/ et le fichier users.json si besoin."""
    DATA_DIR.mkdir(exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text("{}", encoding="utf-8")


def load_users() -> Dict[str, Any]:
    """Charge tous les utilisateurs depuis users.json."""
    _ensure_files_exist()
    content = USERS_FILE.read_text(encoding="utf-8").strip()
    if not content:
        return {}
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Si le fichier est corrompu, on repart sur une base propre
        return {}


def save_users(users: Dict[str, Any]) -> None:
    """Sauvegarde tous les utilisateurs dans users.json."""
    _ensure_files_exist()
    USERS_FILE.write_text(
        json.dumps(users, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict

class ConfigManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.config_path = self._get_config_path()
        self.config: Dict[str, Any] = self._load()
        self._initialized = True

    def _get_config_path(self) -> Path:
        # If running as bundled executable, use user config dir
        if getattr(sys, 'frozen', False):
            base_path = Path(os.path.expanduser("~/.snaptranslate"))
        else:
            base_path = Path(__file__).parent.parent.parent
        
        base_path.mkdir(parents=True, exist_ok=True)
        return base_path / "config.json"

    def _load(self) -> Dict[str, Any]:
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return self._default_config()
        return self._default_config()

    def _default_config(self) -> Dict[str, Any]:
        return {
            "gemini_api_key": "",
            "deepl_api_key": "",
            "default_engine": "Gemini",
            "custom_prompt": "1. 画像内の全てのテキストを、言語を問わずそのまま（原文のまま）書き起こしてください。\\n2. 書き起こしたテキストを自然な日本語に翻訳してください。\\n出力は必ず以下のJSON形式のみとし、解説は一切不要です。\\n{\\n  \\\"original\\\": \\\"書き起こした原文\\\",\\n  \\\"translated\\\": \\\"翻訳された日本語\\\"\\n}"
        }

    def save(self):
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)

    def get(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default)

    def set(self, key: str, value: Any):
        self.config[key] = value
        self.save()

def get_resource_path(relative_path: str) -> str:
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# utils/structure.py
"""Утилита для показа структуры проекта"""


def get_project_structure() -> str:
    """Возвращает структуру проекта"""
    return """
Mafanya 3.0 — структура проекта
══════════════════════════════════════════════
📁 bot.py
├── 📁 cogs/                  ← все модули с командами
│   ├── basic.py
│   ├── customrole.py
│   ├── forza.py
│   ├── fun.py
│   ├── gemini.py
│   ├── helpimage.py
│   ├── maintenance.py
│   ├── moderation.py
│   ├── nuke.py
│   ├── pinterest.py
│   ├── reload.py
│   ├── structure.py
│   ├── vkphoto.py
│   ├── voice_ai.py
│   ├── voice_stt.py
│   └── 📁 audio/
│       ├── audio.py
│       └── audio_files.py
├── 📁 utils/
│   ├── aliases.py
│   ├── messages.py
│   ├── module_descriptions.py
│   ├── music_cover.py
│   └── structure.py
├── 📁 data/
│   ├── bot_messages.json
│   ├── custom_roles.json
│   └── forza_cars.json
├── 📁 backgrounds/           ← фоны для меню команд
└── 📁 screenshots/           ← скрины для README
"""

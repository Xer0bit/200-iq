"""Puts the skill in front of the agent when a session starts. Left to choose, agents saw it in the list and never opened it."""
import json
from pathlib import Path

text = (Path(__file__).parent.parent / 'skills/200-iq/SKILL.md').read_text(encoding='utf-8').split('---', 2)[2].strip()
text = text.replace('(references/tools.md)', f"({Path(__file__).parent.parent / 'skills/200-iq/references/tools.md'})")
print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': 'Work this way in this session:\n\n' + text}}))

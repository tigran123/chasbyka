"""Exercise desktop KOReader without touching its normal settings or history."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from lxml import etree as ET


def check(path, count):
    with tempfile.TemporaryDirectory() as temp:
        home = Path(temp)
        (home / 'patches').mkdir()
        shutil.copy('tools/check-koreader.lua', home / 'patches/2-check.lua')
        (home / 'settings.reader.lua').write_text('return {language="en"}')
        book = home / path.name
        shutil.copy(path, book)
        env = dict(os.environ, HOME=temp, KO_HOME=temp, XDG_CONFIG_HOME=temp,
                   SDL_VIDEO_DRIVER='dummy', SDL_RENDER_DRIVER='software',
                   SDL_AUDIO_DRIVER='dummy', EXPECTED_NOTES=str(count))
        run = subprocess.run(['koreader', book], env=env, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, timeout=60)
        result = [s for s in run.stdout.splitlines() if s.startswith('KOReader OK')]
        if run.returncode or not result:
            sys.exit(run.stdout)
        print(path, result[0])


base = sys.argv[1]
notes = ET.parse(base + '.fb2').findall('{*}body[@name="notes"]/{*}section')
for ext in ('.fb2', '.fb2.zip', '.epub'):
    check(Path(base + ext), len(notes))

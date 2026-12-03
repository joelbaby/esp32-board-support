"""Direct owner entry points preserve the board and support reverse removal."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ.get('XIAOZHI_SOURCE')
FACES=os.environ.get('FACES_SOURCE')

@unittest.skipUnless(BASE and FACES,'Set XIAOZHI_SOURCE and FACES_SOURCE')
class Composition(unittest.TestCase):
    def test_selected_display_is_not_a_wiring_owner(self):
        with tempfile.TemporaryDirectory() as t:
            source=Path(t)/'source'
            subprocess.run(['git','clone','--quiet','--shared',BASE,source],check=True,capture_output=True)
            def board(*options):
                return subprocess.run(['python3',ROOT/'tools/install_xiaozhi.py',source,'--target','esp32c3',*options],capture_output=True,text=True)
            def faces(*options):
                return subprocess.run(['python3',Path(FACES)/'tools/apply_xiaozhi.py',source,'--target','esp32c3','--canonical-board',*options],capture_output=True,text=True)
            result=board('--part','board');self.assertEqual(result.returncode,0,result.stderr)
            pins=(source/'main/boards/pocket-c3/config.h').read_bytes()
            result=faces();self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual((source/'main/boards/pocket-c3/config.h').read_bytes(),pins)
            self.assertIn('PRIV_REQUIRES\n                        animated_faces', (source/'main/CMakeLists.txt').read_text())
            self.assertFalse((source/'main/boards/oled-faces-c3').exists())
            self.assertFalse((source/'main/audio/local_audio_source.h').exists())
            self.assertEqual(board('--part','update-policy').returncode,0)
            self.assertNotEqual(board('--part','board','--remove').returncode,0)
            self.assertEqual(board('--part','update-policy','--remove').returncode,0)
            result=faces('--remove');self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(board('--part','board','--remove').returncode,0)
            self.assertEqual(subprocess.check_output(['git','-C',source,'diff','--name-only'],text=True),'')

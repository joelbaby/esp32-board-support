"""Compile the exact board source against hardware-facing host stubs."""
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
class BoardRuntime(unittest.TestCase):
    def test_recovery_and_every_display_initialization_failure(self):
        with tempfile.TemporaryDirectory() as t:
            for hook in [False,True]:
                binary=Path(t)/('hook' if hook else 'base')
                args=['g++','-std=c++20','-Wall','-Wextra','-Wno-unused-parameter','-I',ROOT/'tests/stubs',ROOT/'tests/board_runtime.cc','-o',binary]
                if hook:args.append('-DWITH_DISPLAY_HOOK')
                subprocess.run(list(map(str,args)),check=True,capture_output=True,text=True)
                subprocess.run([binary],check=True)

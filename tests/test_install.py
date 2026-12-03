"""Direct integration is reversible and refuses overlap before writing."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = os.environ.get('XIAOZHI_SOURCE')

@unittest.skipUnless(BASE, 'Set XIAOZHI_SOURCE to the installed pinned source checkout')
class DirectIntegration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.checkout = Path(self.temp.name) / 'source'
        subprocess.run(['git', 'clone', '--quiet', '--shared', '--no-checkout', BASE, self.checkout], check=True)
        subprocess.run(['git', '-C', self.checkout, 'checkout', '--quiet', '4de00aed740595a8713b01f8332b9b2cf30685bc'], check=True)

    def command(self, *args):
        return subprocess.run(['python3', ROOT/'tools/install_xiaozhi.py', self.checkout,
                               '--target', 'esp32c3', *args], capture_output=True, text=True)

    def test_board_is_independent_reversible_and_duplicate_refused(self):
        result = self.command('--part', 'board')
        self.assertEqual(result.returncode, 0, result.stderr)
        board = self.checkout/'main/boards/pocket-c3/pocket_c3.cc'
        self.assertTrue(board.is_file())
        self.assertFalse((self.checkout/'.board-support-update-policy.json').exists())
        self.assertNotEqual(self.command('--part', 'board').returncode, 0)
        self.assertEqual(self.command('--part', 'board', '--remove').returncode, 0)
        self.assertFalse(board.exists())
        self.assertEqual(subprocess.check_output(['git','-C',self.checkout,'diff','--name-only'],text=True), '')

    def test_policy_is_separate_and_preserves_discovery(self):
        result = self.command('--part', 'update-policy')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.checkout/'main/boards/pocket-c3/pocket_c3.cc').exists())
        app = (self.checkout/'main/application.cc').read_text()
        self.assertIn('#ifndef CONFIG_XIAOZHI_DISABLE_AUTOMATIC_FIRMWARE_UPDATE', app)
        self.assertIn('ota_->MarkCurrentVersionValid()', app)
        self.assertIn('ota_->Activate()', app)
        self.assertEqual(self.command('--part','update-policy','--remove').returncode,0)

    def test_pin_override_round_trip_and_conflict_refusal(self):
        result=self.command('--part','board','--pins','{"DISPLAY_SDA_PIN":4}')
        self.assertEqual(result.returncode,0,result.stderr)
        config=(self.checkout/'main/boards/pocket-c3/config.h').read_text()
        self.assertIn('#define DISPLAY_SDA_PIN GPIO_NUM_4',config)
        self.assertEqual(self.command('--part','board','--remove').returncode,0)
        for pins in ['{"DISPLAY_SDA_PIN":2}','{"BOOT_BUTTON_GPIO":4}','{"UNKNOWN":4}','{"DISPLAY_SDA_PIN":12}']:
            self.assertNotEqual(self.command('--part','board','--pins',pins).returncode,0)
            self.assertFalse((self.checkout/'.board-support-board.json').exists())

    def test_selected_policy_removes_before_board(self):
        self.assertEqual(self.command('--part','board').returncode,0)
        self.assertEqual(self.command('--part','update-policy').returncode,0)
        self.assertNotEqual(self.command('--part','board','--remove').returncode,0)
        self.assertEqual(self.command('--part','update-policy','--remove').returncode,0)
        self.assertEqual(self.command('--part','board','--remove').returncode,0)

    def test_generic_policy_is_usable_on_s3_without_board(self):
        command=['python3',ROOT/'tools/install_xiaozhi.py',self.checkout,'--target','esp32s3','--part','update-policy']
        result=subprocess.run(command,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        import json
        receipt=json.loads((self.checkout/'.board-support-update-policy.json').read_text())
        self.assertEqual(receipt['target'],'esp32s3')
        self.assertEqual(receipt['pins'],{})
        self.assertFalse((self.checkout/'main/boards/pocket-c3').exists())
        self.assertEqual(subprocess.run(command+['--remove'],capture_output=True).returncode,0)

    def test_modified_source_is_not_overwritten(self):
        file = self.checkout/'main/CMakeLists.txt'
        original = file.read_bytes()+b'\n# user edit\n';file.write_bytes(original)
        result = self.command('--part','board')
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(file.read_bytes(),original)
        self.assertFalse((self.checkout/'main/boards/pocket-c3/pocket_c3.cc').exists())

if __name__ == '__main__': unittest.main()

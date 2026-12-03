#!/usr/bin/env python3
"""Install/remove separately selected hardware or automatic-update compatibility."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'integrations/xiaozhi/v2.6.0'
BASE = '4de00aed740595a8713b01f8332b9b2cf30685bc'


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def safe(root, name):
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts or not relative.parts:
        raise ValueError('Invalid path: ' + name)
    for part in (*reversed(relative.parents), relative):
        path = root / part
        if path.is_symlink():
            raise ValueError('Refusing symbolic link: ' + name)
    path = root / relative
    if path.exists() and not path.is_file():
        raise ValueError('Expected file: ' + name)
    return path


def read(path):
    return path.read_bytes() if path.exists() else None


def selected_pins(overrides):
    board = json.loads((ROOT/'boards/pocket-c3/board.json').read_text())
    if not isinstance(overrides, dict) or overrides.keys() - board['pins'].keys():
        raise ValueError('Unknown pin override')
    pins = dict(board['pins'])
    for key, value in overrides.items():
        if (key in board['fixed_pins'] or type(value) is not int
                or value not in board['override_gpio_values']):
            raise ValueError('Unsupported pin override: ' + key)
        pins[key] = value
    if len(set(pins.values())) != len(pins):
        raise ValueError('Conflicting GPIO assignments')
    return pins


def copied_bytes(copies, pins):
    expected = json.loads((DATA/'copied-files.json').read_text())
    result = {}
    for source, destination in copies.items():
        data = safe(ROOT, source).read_bytes()
        if digest(data) != expected[source]:
            raise ValueError('Shipped source inventory mismatch: ' + source)
        if destination.endswith('/config.h'):
            text = data.decode()
            for name, value in pins.items():
                text, count = re.subn(r'(#define '+name+r'\s+)GPIO_NUM_\d+',
                                     lambda m:m[1]+'GPIO_NUM_'+str(value), text)
                if count != 1:
                    raise ValueError('Pin declaration missing: ' + name)
            data = text.encode()
        result[destination] = data
    return result


def transact(root, part, remove, overrides, target):
    if part == 'board' and target != 'esp32c3':
        raise ValueError('The Pocket board requires ESP32-C3')
    marker = f'.board-support-{part}.json'
    records = json.loads((DATA/'patch-files.json').read_text())[part]
    copies = json.loads((DATA/'copies.json').read_text())[part]
    if part != 'board' and overrides:
        raise ValueError('Pins apply only to the board selection')
    originals = {}
    def get(name):
        if name not in originals:
            originals[name] = read(safe(root,name))
        return originals[name]
    current = get(marker)
    with tempfile.TemporaryDirectory(prefix='.board-support-', dir=root) as temporary:
        stage = Path(temporary)
        if remove:
            if current is None:
                raise ValueError('No installation receipt')
            receipt = json.loads(current)
            if (receipt.keys() != {'format','base','target','part','pins','originals','after','copied'}
                    or receipt['format'] != 1 or receipt['base'] != BASE
                    or receipt['target'] != target or receipt['part'] != part
                    or receipt['originals'].keys() != records.keys()
                    or receipt['after'].keys() != records.keys()):
                raise ValueError('Invalid receipt inventory')
            pins = selected_pins({k:v for k,v in receipt['pins'].items()
                                  if k not in json.loads((ROOT/'boards/pocket-c3/board.json').read_text())['fixed_pins']}) if part == 'board' else {}
            if pins != receipt['pins']:
                raise ValueError('Invalid receipt pins')
            copied = copied_bytes(copies,pins)
            if receipt['copied'] != {n:digest(d) for n,d in copied.items()}:
                raise ValueError('Invalid copied inventory')
            changes = {n:s.encode() for n,s in receipt['originals'].items()}
            for name, data in changes.items():
                if records[name].get(digest(data)) != receipt['after'][name]:
                    raise ValueError('Invalid original source receipt: '+name)
            for name, expected in (receipt['after'] | receipt['copied']).items():
                if digest(get(name)) != expected:
                    raise ValueError('Modified installed file: '+name)
            changes.update(dict.fromkeys(copied));changes[marker] = None
        else:
            if current is not None:
                raise ValueError('Already installed; refusing overwrite')
            pins = selected_pins(overrides) if part == "board" else {}
            copied = copied_bytes(copies,pins)
            git(stage,'init','--quiet','--template=')
            for name, allowed in records.items():
                data = get(name)
                if digest(data) not in allowed:
                    raise ValueError('Incompatible/modified source: '+name)
                path = stage/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
            # A later owner may append a Kconfig menu after the original EOF.
            # Exact before/after inventories still bind the entire patched files.
            git(stage,'apply','--unidiff-zero','--whitespace=nowarn',str(DATA/f'{part}.patch'))
            changes = {}
            for name, allowed in records.items():
                data = (stage/name).read_bytes()
                if digest(data) != allowed[digest(originals[name])]:
                    raise ValueError('Installed patch mismatch: '+name)
                changes[name] = data
            for name,data in copied.items():
                if get(name) is not None:
                    raise ValueError('Refusing existing destination: '+name)
                changes[name] = data
            receipt = {'format':1,'base':BASE,'target':target,'part':part,'pins':pins,
                       'originals':{n:originals[n].decode() for n in records},
                       'after':{n:digest(changes[n]) for n in records},
                       'copied':{n:digest(d) for n,d in copied.items()}}
            changes[marker] = (json.dumps(receipt,indent=2)+'\n').encode()
        # Complete preflight and backups before publishing any file.
        for name in changes:
            get(name)
        replacements = {}
        for index,(name,data) in enumerate(changes.items()):
            if data is not None:
                file = stage/f'replacement-{index}';file.write_bytes(data);replacements[name]=file
        for name,data in originals.items():
            if read(safe(root,name)) != data:
                raise ValueError('Source changed during installation: '+name)
        done=[];directories=[]
        try:
            for name,data in changes.items():
                path=safe(root,name)
                for parent in reversed(Path(name).parents):
                    directory=root/parent
                    if not directory.exists():directory.mkdir();directories.append(directory)
                if data is None:path.unlink()
                else:os.replace(replacements[name],path)
                done.append(name)
        except BaseException:
            for name in reversed(done):
                path=root/name
                if originals[name] is None:path.unlink(missing_ok=True)
                else:path.write_bytes(originals[name])
            for directory in reversed(directories):directory.rmdir()
            raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout',type=Path)
    parser.add_argument('--target',choices=['esp32c3','esp32s3'],required=True)
    parser.add_argument('--part',choices=['board','update-policy'],required=True)
    parser.add_argument('--pins',default='{}',help='JSON mapping of supported pin overrides')
    parser.add_argument('--remove',action='store_true')
    args=parser.parse_args();root=args.checkout.resolve()
    try:
        if git(root,'rev-parse','HEAD') != BASE or Path(git(root,'rev-parse','--show-toplevel')).resolve()!=root:
            raise ValueError('Use the exact pinned XiaoZhi checkout root')
        for name,pattern in [('sdkconfig',rb'^CONFIG_IDF_TARGET="([^"]+)"'),('dependencies.lock',rb'^target: ([^\r\n]+)')]:
            match=re.search(pattern,read(safe(root,name)) or b'',re.M)
            if match and match[1]!=args.target.encode():raise ValueError('Conflicting target: '+name)
        guard=Path(git(root,'rev-parse','--absolute-git-dir'))/'board-support-install.lock'
        guard.mkdir()
        try:transact(root,args.part,args.remove,json.loads(args.pins),args.target)
        finally:guard.rmdir()
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError) as error:
        parser.exit(1,f'Refusing: {error}\n')
    print(('Removed ' if args.remove else 'Installed ')+args.part)

if __name__=='__main__':main()

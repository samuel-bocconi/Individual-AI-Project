import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import archive
from evidence import seal

class ArchiveTests(unittest.TestCase):
    def test_original_seals_and_changed_archive_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);run=root/'results/test';run.mkdir(parents=True)
            (run/'output.csv').write_text('measure,value\nsynthetic,3\n')
            (run/'seal.json').write_text(json.dumps(seal(run)))
            path=root/'evidence.zip'
            with patch.object(archive,'ROOT',root):
                result=archive.pack([run],path)
            self.assertEqual('verified',result['status'])
            self.assertEqual(1,result['seal_entries_checked'])
            changed=root/'changed.zip'
            with zipfile.ZipFile(path) as source,zipfile.ZipFile(changed,'x') as target:
                for name in source.namelist():
                    target.writestr(name,b'altered' if name.endswith('output.csv') else source.read(name))
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                archive.verify(changed)

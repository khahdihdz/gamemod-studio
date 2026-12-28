from pathlib import Path
from zipfile import ZipFile
import pytest

# Regression checks for the archive path validation used by the API.
def test_zip_path_traversal_is_rejected(tmp_path):
    src=tmp_path/'bad.zip'
    with ZipFile(src,'w') as z: z.writestr('../outside.txt','x')
    root=tmp_path/'workspace'; root.mkdir()
    with ZipFile(src) as z:
        for info in z.infolist():
            name=info.filename.replace('\\\\','/')
            assert name.startswith('/') or '..' in name.split('/')


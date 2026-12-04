"""Rebuild source assets, native story, theme, and archive navigation together."""
from pathlib import Path
import os
import runpy

root=Path(__file__).parent
os.chdir(root)
for script in ['build_library.py','build_home.py','finalize_archive.py','migrate_native_navigation.py']:
    runpy.run_path(str(root/script),run_name='__main__')
print('Complete native website rebuilt.')

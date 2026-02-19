import PyInstaller.__main__
import os
import pypandoc

# Get pandoc path
try:
    pandoc_path = pypandoc.get_pandoc_path()
    pandoc_dir = os.path.dirname(pandoc_path)
except:
    pandoc_path = None
    pandoc_dir = None

args = [
    'main.py',
    '--onefile',
    '--windowed',
    '--name=EbookToPDFConverter',
    '--icon=icon.ico',
    '--add-data=style.qss;.',
    '--add-data=converter.py;.',
    '--add-data=main_window.py;.',
    '--add-data=icon.png;.',
    '--add-data=icon.ico;.',
]

if pandoc_dir:
    # Bundle pandoc if possible
    args.append(f'--add-data={pandoc_dir};pandoc')

PyInstaller.__main__.run(args)

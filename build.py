"""
build.py
---------
Script auxiliar para gerar o executável Windows com PyInstaller.

Uso:
    python build.py

Requisitos:
    pip install pyinstaller
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent

comando = [
    sys.executable, "-m", "PyInstaller",
    "--onefile",                            # tudo em um único .exe
    "--windowed",                           # sem janela de console
    "--name", "ChefReceitas",               # nome do .exe
    "--distpath", str(BASE_DIR / "dist"),   # pasta de saída
    "--workpath", str(BASE_DIR / "build"),  # pasta de trabalho
    "--specpath", str(BASE_DIR),

    # Dados extras empacotados
    f"--add-data=receitas.db{';' if sys.platform=='win32' else ':'}.",
    f"--add-data=assets{';' if sys.platform=='win32' else ':'}assets",
    f"--add-data=backups{';' if sys.platform=='win32' else ':'}backups",
    f"--add-data=pdfs{';' if sys.platform=='win32' else ':'}pdfs",

    # Imports ocultos que o PyInstaller pode não detectar automaticamente
    "--hidden-import=customtkinter",
    "--hidden-import=PIL._tkinter_finder",
    "--hidden-import=reportlab",
    "--hidden-import=sqlite3",

    str(BASE_DIR / "main.py"),
]

print("🔨  Iniciando build com PyInstaller...")
print("Comando:", " ".join(comando))
print()

resultado = subprocess.run(comando, cwd=str(BASE_DIR))

if resultado.returncode == 0:
    print()
    print("✅  Build concluído! Executável em: dist/ChefReceitas.exe")
else:
    print()
    print("❌  Build falhou. Verifique os erros acima.")
    sys.exit(1)

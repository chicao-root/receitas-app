"""
main.py
--------
Ponto de entrada do Chef & Receitas.

Execução:
    python main.py

Gerar executável Windows:
    pyinstaller --onefile --windowed --name "ChefReceitas" \
        --add-data "receitas.db;." \
        --add-data "assets;assets" \
        --icon assets/logo/logo.ico \
        main.py
"""

import sys
import os


# ── Garante que o diretório raiz do projeto está no sys.path ───────────────
# (necessário para imports relativos funcionarem tanto ao rodar diretamente
#  quanto via PyInstaller --onefile)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# ── Inicializa banco de dados ──────────────────────────────────────────────
from banco.conexao import inicializar_banco
inicializar_banco()

# ── Inicia interface ───────────────────────────────────────────────────────
from interface.janela_principal import JanelaPrincipal

if __name__ == "__main__":
    app = JanelaPrincipal()
    app.mainloop()

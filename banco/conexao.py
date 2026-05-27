"""
banco/conexao.py
----------------
Gerenciamento da conexão com o banco de dados SQLite.
Cria as tabelas automaticamente na primeira execução.
"""

import sqlite3
import os
from pathlib import Path


# Caminho base do projeto (pasta raiz do app)
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "receitas.db"


def get_connection() -> sqlite3.Connection:
    """
    Retorna uma conexão com o banco de dados SQLite.
    Habilita o modo de chaves estrangeiras e configura
    o row_factory para retornar dicionários.
    """
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row      # acesso por nome de coluna
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inicializar_banco():
    """
    Cria todas as tabelas necessárias caso ainda não existam.
    Chamada uma única vez na inicialização do app.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ─── Tabela de categorias ───────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nome        TEXT    NOT NULL UNIQUE,
            descricao   TEXT,
            cor         TEXT    DEFAULT '#E8A427',
            criada_em   TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # ─── Tabela de receitas ─────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS receitas (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nome            TEXT    NOT NULL,
            categoria_id    INTEGER REFERENCES categorias(id) ON DELETE SET NULL,
            ingredientes    TEXT    NOT NULL,
            modo_preparo    TEXT    NOT NULL,
            tempo_preparo   INTEGER DEFAULT 0,          -- em minutos
            rendimento      TEXT,
            observacoes     TEXT,
            foto_path       TEXT,
            favorita        INTEGER DEFAULT 0,          -- 0=Não, 1=Sim
            criada_em       TEXT    DEFAULT (datetime('now','localtime')),
            atualizada_em   TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # ─── Inserir categorias padrão se tabela estiver vazia ──────────────────
    cursor.execute("SELECT COUNT(*) FROM categorias")
    if cursor.fetchone()[0] == 0:
        categorias_padrao = [
            ("Café da Manhã",  "Receitas matinais",         "#F4A261"),
            ("Almoço",         "Pratos para o almoço",      "#2A9D8F"),
            ("Jantar",         "Refeições noturnas",        "#264653"),
            ("Sobremesas",     "Doces e sobremesas",        "#E76F51"),
            ("Lanches",        "Petiscos e salgados",       "#E9C46A"),
            ("Bebidas",        "Sucos, drinks e vitaminas", "#457B9D"),
            ("Fitness",        "Receitas saudáveis",        "#52B788"),
            ("Internacional",  "Culinária do mundo",        "#9B5DE5"),
        ]
        cursor.executemany(
            "INSERT INTO categorias (nome, descricao, cor) VALUES (?, ?, ?)",
            categorias_padrao,
        )

    conn.commit()
    conn.close()

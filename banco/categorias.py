"""
banco/categorias.py
--------------------
Camada de acesso a dados (DAO) para categorias culinárias.
"""

from typing import Optional
from banco.conexao import get_connection


# ════════════════════════════════════════════════════════════════════════════
#  LEITURA
# ════════════════════════════════════════════════════════════════════════════

def listar_categorias() -> list[dict]:
    """Retorna todas as categorias ordenadas por nome."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM categorias ORDER BY nome"
        ).fetchall()
        return [dict(r) for r in rows]


def buscar_categoria_por_id(cat_id: int) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM categorias WHERE id = ?", (cat_id,)
        ).fetchone()
        return dict(row) if row else None


def buscar_categoria_por_nome(nome: str) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM categorias WHERE nome = ?", (nome,)
        ).fetchone()
        return dict(row) if row else None


# ════════════════════════════════════════════════════════════════════════════
#  ESCRITA
# ════════════════════════════════════════════════════════════════════════════

def criar_categoria(nome: str, descricao: str = "", cor: str = "#E8A427") -> int:
    """
    Insere uma nova categoria e retorna o ID gerado.
    Lança ValueError se o nome já existir.
    """
    nome = nome.strip()
    if not nome:
        raise ValueError("O nome da categoria não pode ser vazio.")

    if buscar_categoria_por_nome(nome):
        raise ValueError(f"Já existe uma categoria com o nome '{nome}'.")

    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO categorias (nome, descricao, cor) VALUES (?, ?, ?)",
            (nome, descricao.strip(), cor),
        )
        conn.commit()
        return cur.lastrowid


def atualizar_categoria(cat_id: int, nome: str, descricao: str = "", cor: str = "#E8A427"):
    """Atualiza nome, descrição e cor de uma categoria existente."""
    nome = nome.strip()
    if not nome:
        raise ValueError("O nome da categoria não pode ser vazio.")

    # Verificar duplicata excluindo o próprio registro
    with get_connection() as conn:
        conflito = conn.execute(
            "SELECT id FROM categorias WHERE nome = ? AND id != ?",
            (nome, cat_id),
        ).fetchone()
        if conflito:
            raise ValueError(f"Já existe outra categoria com o nome '{nome}'.")

        conn.execute(
            "UPDATE categorias SET nome=?, descricao=?, cor=? WHERE id=?",
            (nome, descricao.strip(), cor, cat_id),
        )
        conn.commit()


def excluir_categoria(cat_id: int):
    """
    Remove uma categoria. Receitas associadas ficam com categoria_id = NULL
    (graças ao ON DELETE SET NULL definido na tabela de receitas).
    """
    with get_connection() as conn:
        conn.execute("DELETE FROM categorias WHERE id = ?", (cat_id,))
        conn.commit()


def total_receitas_por_categoria() -> dict[int, int]:
    """Retorna {categoria_id: total_receitas} para exibição no dashboard."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT categoria_id, COUNT(*) AS total
            FROM receitas
            WHERE categoria_id IS NOT NULL
            GROUP BY categoria_id
            """
        ).fetchall()
        return {r["categoria_id"]: r["total"] for r in rows}

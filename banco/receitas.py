"""
banco/receitas.py
-----------------
Camada de acesso a dados (DAO) para receitas culinárias.
Contém todas as operações CRUD + busca avançada.
"""

from typing import Optional
from banco.conexao import get_connection


# ════════════════════════════════════════════════════════════════════════════
#  LEITURA / BUSCA
# ════════════════════════════════════════════════════════════════════════════

def listar_receitas(apenas_favoritas: bool = False) -> list[dict]:
    """
    Retorna todas as receitas com o nome da categoria agregado.
    Se apenas_favoritas=True, filtra somente as marcadas como favorita.
    """
    filtro = "WHERE r.favorita = 1" if apenas_favoritas else ""
    sql = f"""
        SELECT
            r.*,
            c.nome  AS categoria_nome,
            c.cor   AS categoria_cor
        FROM receitas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        {filtro}
        ORDER BY r.nome
    """
    with get_connection() as conn:
        rows = conn.execute(sql).fetchall()
        return [dict(r) for r in rows]


def buscar_receita_por_id(receita_id: int) -> Optional[dict]:
    sql = """
        SELECT r.*, c.nome AS categoria_nome, c.cor AS categoria_cor
        FROM receitas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        WHERE r.id = ?
    """
    with get_connection() as conn:
        row = conn.execute(sql, (receita_id,)).fetchone()
        return dict(row) if row else None


def buscar_receitas(
    termo: str = "",
    categoria_id: Optional[int] = None,
    apenas_favoritas: bool = False,
) -> list[dict]:
    """
    Busca receitas com filtros combinados:
    - termo: pesquisa no nome e nos ingredientes
    - categoria_id: filtra por categoria específica
    - apenas_favoritas: somente favoritas
    """
    condicoes = []
    params: list = []

    if termo:
        condicoes.append("(r.nome LIKE ? OR r.ingredientes LIKE ?)")
        like = f"%{termo}%"
        params.extend([like, like])

    if categoria_id is not None:
        condicoes.append("r.categoria_id = ?")
        params.append(categoria_id)

    if apenas_favoritas:
        condicoes.append("r.favorita = 1")

    where = ("WHERE " + " AND ".join(condicoes)) if condicoes else ""

    sql = f"""
        SELECT r.*, c.nome AS categoria_nome, c.cor AS categoria_cor
        FROM receitas r
        LEFT JOIN categorias c ON c.id = r.categoria_id
        {where}
        ORDER BY r.nome
    """
    with get_connection() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


# ════════════════════════════════════════════════════════════════════════════
#  ESCRITA
# ════════════════════════════════════════════════════════════════════════════

def criar_receita(dados: dict) -> int:
    """
    Insere uma nova receita. `dados` deve conter ao menos:
        nome, ingredientes, modo_preparo
    Campos opcionais: categoria_id, tempo_preparo, rendimento,
                      observacoes, foto_path, favorita
    Retorna o ID gerado.
    """
    _validar_receita(dados)

    sql = """
        INSERT INTO receitas
            (nome, categoria_id, ingredientes, modo_preparo,
             tempo_preparo, rendimento, observacoes, foto_path, favorita)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    with get_connection() as conn:
        cur = conn.execute(sql, _extrair_params(dados))
        conn.commit()
        return cur.lastrowid


def atualizar_receita(receita_id: int, dados: dict):
    """Atualiza todos os campos de uma receita existente."""
    _validar_receita(dados)

    sql = """
        UPDATE receitas SET
            nome          = ?,
            categoria_id  = ?,
            ingredientes  = ?,
            modo_preparo  = ?,
            tempo_preparo = ?,
            rendimento    = ?,
            observacoes   = ?,
            foto_path     = ?,
            favorita      = ?,
            atualizada_em = datetime('now','localtime')
        WHERE id = ?
    """
    with get_connection() as conn:
        conn.execute(sql, _extrair_params(dados) + [receita_id])
        conn.commit()


def excluir_receita(receita_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM receitas WHERE id = ?", (receita_id,))
        conn.commit()


def duplicar_receita(receita_id: int) -> int:
    """
    Cria uma cópia da receita com "(Cópia)" no nome.
    Retorna o ID da nova receita.
    """
    original = buscar_receita_por_id(receita_id)
    if not original:
        raise ValueError(f"Receita {receita_id} não encontrada.")

    dados = dict(original)
    dados["nome"] = f"{original['nome']} (Cópia)"
    dados.pop("id", None)
    dados.pop("criada_em", None)
    dados.pop("atualizada_em", None)
    dados.pop("categoria_nome", None)
    dados.pop("categoria_cor", None)

    return criar_receita(dados)


def alternar_favorita(receita_id: int):
    """Alterna o estado de favorita (0 → 1 ou 1 → 0)."""
    with get_connection() as conn:
        conn.execute(
            "UPDATE receitas SET favorita = 1 - favorita WHERE id = ?",
            (receita_id,),
        )
        conn.commit()


# ════════════════════════════════════════════════════════════════════════════
#  ESTATÍSTICAS
# ════════════════════════════════════════════════════════════════════════════

def estatisticas() -> dict:
    """Dados para o painel (dashboard) inicial."""
    with get_connection() as conn:
        total      = conn.execute("SELECT COUNT(*) FROM receitas").fetchone()[0]
        favoritas  = conn.execute("SELECT COUNT(*) FROM receitas WHERE favorita=1").fetchone()[0]
        categorias = conn.execute("SELECT COUNT(*) FROM categorias").fetchone()[0]
        recentes   = conn.execute(
            """
            SELECT r.nome, c.nome AS categoria_nome
            FROM receitas r
            LEFT JOIN categorias c ON c.id = r.categoria_id
            ORDER BY r.criada_em DESC
            LIMIT 5
            """
        ).fetchall()
        return {
            "total_receitas":    total,
            "total_favoritas":   favoritas,
            "total_categorias":  categorias,
            "receitas_recentes": [dict(r) for r in recentes],
        }


# ════════════════════════════════════════════════════════════════════════════
#  AUXILIARES PRIVADAS
# ════════════════════════════════════════════════════════════════════════════

def _validar_receita(dados: dict):
    if not str(dados.get("nome", "")).strip():
        raise ValueError("O campo 'Nome' é obrigatório.")
    if not str(dados.get("ingredientes", "")).strip():
        raise ValueError("O campo 'Ingredientes' é obrigatório.")
    if not str(dados.get("modo_preparo", "")).strip():
        raise ValueError("O campo 'Modo de preparo' é obrigatório.")


def _extrair_params(dados: dict) -> list:
    return [
        str(dados.get("nome", "")).strip(),
        dados.get("categoria_id") or None,
        str(dados.get("ingredientes", "")).strip(),
        str(dados.get("modo_preparo", "")).strip(),
        int(dados.get("tempo_preparo") or 0),
        str(dados.get("rendimento", "")).strip() or None,
        str(dados.get("observacoes", "")).strip() or None,
        dados.get("foto_path") or None,
        int(dados.get("favorita") or 0),
    ]

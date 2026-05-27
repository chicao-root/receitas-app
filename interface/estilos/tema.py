"""
interface/estilos/tema.py
--------------------------
Paleta de cores, fontes e medidas do tema escuro do app.
Centraliza todos os valores visuais para fácil manutenção.
"""

# ════════════════════════════════════════════════════════════════════════════
#  CORES PRINCIPAIS
# ════════════════════════════════════════════════════════════════════════════

CORES = {
    # Fundo
    "bg_janela":       "#0F1117",   # fundo principal
    "bg_sidebar":      "#161B22",   # painel lateral
    "bg_card":         "#1C2128",   # cards e painéis
    "bg_input":        "#21262D",   # campos de entrada
    "bg_hover":        "#2D333B",   # hover geral

    # Texto
    "texto_primario":  "#E6EDF3",   # texto principal
    "texto_secundario":"#8B949E",   # subtítulos, placeholders
    "texto_desabilitado":"#484F58",

    # Acento (laranja quente — identidade culinária)
    "acento":          "#E8A427",   # cor de destaque principal
    "acento_hover":    "#F0B94A",
    "acento_escuro":   "#B07D19",

    # Sucesso / Erro / Aviso
    "sucesso":         "#3FB950",
    "erro":            "#F85149",
    "aviso":           "#D29922",
    "info":            "#58A6FF",

    # Bordas
    "borda":           "#30363D",
    "borda_foco":      "#E8A427",

    # Sidebar itens
    "sidebar_item_ativo":   "#E8A427",
    "sidebar_item_normal":  "#8B949E",
    "sidebar_item_bg_ativo":"#21262D",
}

# ════════════════════════════════════════════════════════════════════════════
#  TIPOGRAFIA
# ════════════════════════════════════════════════════════════════════════════

FONTES = {
    "titulo_app":    ("Segoe UI", 20, "bold"),
    "titulo_tela":   ("Segoe UI", 16, "bold"),
    "subtitulo":     ("Segoe UI", 13, "bold"),
    "corpo":         ("Segoe UI", 12),
    "corpo_negrito": ("Segoe UI", 12, "bold"),
    "pequena":       ("Segoe UI", 11),
    "micro":         ("Segoe UI", 10),
    "botao":         ("Segoe UI", 12, "bold"),
    "stat":          ("Segoe UI", 28, "bold"),
    "stat_label":    ("Segoe UI", 11),
    "input":         ("Segoe UI", 12),
}

# ════════════════════════════════════════════════════════════════════════════
#  DIMENSÕES
# ════════════════════════════════════════════════════════════════════════════

SIDEBAR_LARGURA    = 220
HEADER_ALTURA      = 60
CARD_RAIO          = 12
BOTAO_RAIO         = 8
INPUT_RAIO         = 8
PADDING_PADRAO     = 16

# ════════════════════════════════════════════════════════════════════════════
#  ÍCONES UNICODE (Fallback sem arquivos externos)
# ════════════════════════════════════════════════════════════════════════════

ICONES = {
    "home":        "🏠",
    "receitas":    "🍽️",
    "favoritas":   "⭐",
    "categorias":  "🏷️",
    "busca":       "🔍",
    "adicionar":   "➕",
    "editar":      "✏️",
    "excluir":     "🗑️",
    "duplicar":    "📋",
    "pdf":         "📄",
    "backup":      "💾",
    "restaurar":   "♻️",
    "favorito_on": "⭐",
    "favorito_off":"☆",
    "foto":        "📷",
    "fechar":      "✕",
    "salvar":      "💾",
    "cancelar":    "✕",
    "imprimir":    "🖨️",
    "config":      "⚙️",
    "logo":        "👨‍🍳",
    "seta_voltar": "←",
    "check":       "✓",
    "relogio":     "⏱️",
    "porcao":      "🍴",
}


def habilitar_scroll_mouse(frame):
    """Permite rolar CTkScrollableFrame com a roda do mouse sobre qualquer filho."""
    canvas = frame._parent_canvas

    def _rolar(event):
        if event.num == 4:
            canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            canvas.yview_scroll(1, "units")
        else:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _ativar(e):
        canvas.bind_all("<MouseWheel>", _rolar)
        canvas.bind_all("<Button-4>",   _rolar)
        canvas.bind_all("<Button-5>",   _rolar)

    def _desativar(e):
        canvas.unbind_all("<MouseWheel>")
        canvas.unbind_all("<Button-4>")
        canvas.unbind_all("<Button-5>")

    frame.bind("<Enter>", _ativar)
    frame.bind("<Leave>", _desativar)

"""
interface/telas/lista_receitas.py
-----------------------------------
Tela de listagem com busca em tempo real, filtro por categoria e favoritas.
"""

import customtkinter as ctk
from interface.estilos.tema import CORES, FONTES, ICONES, PADDING_PADRAO, CARD_RAIO, habilitar_scroll_mouse
import banco.receitas as dao_rec
import banco.categorias as dao_cat


class TelaListaReceitas(ctk.CTkFrame):
    """Grade de cards de receitas com busca integrada."""

    def __init__(self, parent, abrir_detalhe_cb, abrir_form_cb, **kwargs):
        super().__init__(parent, fg_color=CORES["bg_janela"], **kwargs)
        self._abrir_detalhe = abrir_detalhe_cb   # callback(receita_id)
        self._abrir_form    = abrir_form_cb        # callback(receita_id=None)
        self._filtro_cat    = None
        self._so_favoritas  = False
        self._receitas      = []
        self._construir()

    # ── Público ──────────────────────────────────────────────────────────────

    def atualizar(self):
        self._atualizar_categorias_combo()
        self._buscar()

    # ── Construção ───────────────────────────────────────────────────────────

    def _construir(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── Barra de ferramentas ─────────────────────────────────────────────
        toolbar = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=0, height=56)
        toolbar.grid(row=0, column=0, sticky="ew")
        toolbar.grid_propagate(False)
        toolbar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(toolbar, text=f"{ICONES['receitas']}  Receitas", font=FONTES["titulo_tela"],
                     text_color=CORES["texto_primario"]).grid(row=0, column=0, padx=PADDING_PADRAO, pady=16)

        # Botão nova receita
        ctk.CTkButton(
            toolbar, text=f"{ICONES['adicionar']}  Nova Receita",
            font=FONTES["botao"], fg_color=CORES["acento"], hover_color=CORES["acento_hover"],
            text_color="#000000", corner_radius=CARD_RAIO, width=150,
            command=lambda: self._abrir_form(None),
        ).grid(row=0, column=2, padx=PADDING_PADRAO, pady=12)

        # ── Filtros ───────────────────────────────────────────────────────────
        filtros = ctk.CTkFrame(self, fg_color=CORES["bg_sidebar"], corner_radius=0, height=52)
        filtros.grid(row=1, column=0, sticky="ew")
        filtros.grid_propagate(False)
        filtros.grid_columnconfigure(1, weight=1)

        # Campo de busca
        self._var_busca = ctk.StringVar()
        self._var_busca.trace_add("write", lambda *_: self._buscar())
        entrada_busca = ctk.CTkEntry(
            filtros, placeholder_text=f"{ICONES['busca']}  Buscar por nome ou ingrediente...",
            textvariable=self._var_busca, font=FONTES["input"],
            fg_color=CORES["bg_input"], border_color=CORES["borda"],
            text_color=CORES["texto_primario"], corner_radius=8,
        )
        entrada_busca.grid(row=0, column=1, sticky="ew", padx=(8,8), pady=10)

        # Combo categorias
        self._var_cat = ctk.StringVar(value="Todas as categorias")
        self._combo_cat = ctk.CTkComboBox(
            filtros, variable=self._var_cat, values=["Todas as categorias"],
            font=FONTES["pequena"], fg_color=CORES["bg_input"],
            button_color=CORES["acento"], border_color=CORES["borda"],
            text_color=CORES["texto_primario"], corner_radius=8, width=200,
            command=self._filtro_categoria_mudou,
        )
        self._combo_cat.grid(row=0, column=2, padx=(0,8), pady=10)

        # Toggle favoritas
        self._var_fav = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            filtros, text="⭐ Só favoritas", variable=self._var_fav,
            font=FONTES["pequena"], text_color=CORES["texto_primario"],
            fg_color=CORES["acento"], hover_color=CORES["acento_hover"],
            command=self._buscar,
        ).grid(row=0, column=3, padx=(0,16), pady=10)

        # ── Área de resultados (scroll) ──────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=CORES["bg_janela"], scrollbar_button_color=CORES["bg_hover"],
        )
        self._scroll.grid(row=2, column=0, sticky="nsew", padx=PADDING_PADRAO, pady=PADDING_PADRAO)
        self._scroll.grid_columnconfigure((0,1,2), weight=1)
        habilitar_scroll_mouse(self._scroll)

        self._atualizar_categorias_combo()
        self._buscar()

    # ── Lógica de filtro/busca ────────────────────────────────────────────────

    def _atualizar_categorias_combo(self):
        cats = dao_cat.listar_categorias()
        self._mapa_cat = {"Todas as categorias": None}
        for c in cats:
            self._mapa_cat[c["nome"]] = c["id"]
        self._combo_cat.configure(values=list(self._mapa_cat.keys()))

    def _filtro_categoria_mudou(self, valor):
        self._buscar()

    def _buscar(self):
        termo       = self._var_busca.get().strip()
        nome_cat    = self._var_cat.get()
        cat_id      = self._mapa_cat.get(nome_cat)
        so_fav      = self._var_fav.get()

        self._receitas = dao_rec.buscar_receitas(termo, cat_id, so_fav)
        self._renderizar_grade()

    def _renderizar_grade(self):
        for w in self._scroll.winfo_children():
            w.destroy()

        if not self._receitas:
            ctk.CTkLabel(
                self._scroll,
                text="😔  Nenhuma receita encontrada.",
                font=FONTES["subtitulo"],
                text_color=CORES["texto_secundario"],
            ).grid(row=0, column=0, columnspan=3, pady=60)
            return

        colunas = 3
        for idx, rec in enumerate(self._receitas):
            linha = idx // colunas
            col   = idx %  colunas
            self._card_receita(self._scroll, rec, linha, col)

    def _card_receita(self, parent, rec, linha, col):
        card = ctk.CTkFrame(parent, fg_color=CORES["bg_card"], corner_radius=CARD_RAIO, cursor="hand2")
        card.grid(row=linha, column=col, padx=8, pady=8, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        # Faixa de categoria (cor)
        cor_cat = rec.get("categoria_cor") or CORES["borda"]
        faixa = ctk.CTkFrame(card, fg_color=cor_cat, height=6, corner_radius=0)
        faixa.grid(row=0, column=0, sticky="ew")

        # Corpo do card
        corpo = ctk.CTkFrame(card, fg_color="transparent")
        corpo.grid(row=1, column=0, sticky="ew", padx=12, pady=10)
        corpo.grid_columnconfigure(0, weight=1)

        # Ícone de favorita
        fav_texto = ICONES["favorito_on"] if rec["favorita"] else ICONES["favorito_off"]
        ctk.CTkLabel(corpo, text=fav_texto, font=("Segoe UI", 14),
                     text_color=CORES["acento"]).grid(row=0, column=1, sticky="e")

        # Nome
        ctk.CTkLabel(
            corpo, text=rec["nome"], font=FONTES["corpo_negrito"],
            text_color=CORES["texto_primario"], anchor="w", wraplength=160,
        ).grid(row=0, column=0, sticky="w")

        # Categoria
        cat_nome = rec.get("categoria_nome") or "Sem categoria"
        ctk.CTkLabel(
            corpo, text=cat_nome, font=FONTES["micro"],
            text_color=CORES["texto_secundario"], anchor="w",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2,6))

        # Tempo e rendimento
        info_linha = ctk.CTkFrame(corpo, fg_color="transparent")
        info_linha.grid(row=2, column=0, columnspan=2, sticky="w")

        if rec.get("tempo_preparo"):
            ctk.CTkLabel(info_linha, text=f"⏱ {rec['tempo_preparo']}min",
                         font=FONTES["micro"], text_color=CORES["texto_secundario"]).pack(side="left", padx=(0,10))

        if rec.get("rendimento"):
            ctk.CTkLabel(info_linha, text=f"🍴 {rec['rendimento']}",
                         font=FONTES["micro"], text_color=CORES["texto_secundario"]).pack(side="left")

        # Botões de ação
        acoes = ctk.CTkFrame(card, fg_color=CORES["bg_hover"], corner_radius=0)
        acoes.grid(row=2, column=0, sticky="ew")

        for txt, cmd, cor in [
            ("Ver", lambda r=rec["id"]: self._abrir_detalhe(r), CORES["info"]),
            ("Editar", lambda r=rec["id"]: self._abrir_form(r), CORES["acento"]),
        ]:
            ctk.CTkButton(
                acoes, text=txt, font=FONTES["micro"],
                fg_color="transparent", hover_color=CORES["bg_card"],
                text_color=cor, height=28, corner_radius=0,
                command=cmd,
            ).pack(side="left", expand=True, fill="x")

"""
interface/componentes/sidebar.py
----------------------------------
Menu lateral fixo com navegação entre telas.
"""

import customtkinter as ctk
from interface.estilos.tema import (
    CORES, FONTES, ICONES,
    SIDEBAR_LARGURA, PADDING_PADRAO,
)


# ─── Itens do menu ───────────────────────────────────────────────────────────
MENU_ITENS = [
    ("dashboard",   ICONES["home"],       "Início"),
    ("receitas",    ICONES["receitas"],   "Receitas"),
    ("favoritas",   ICONES["favoritas"],  "Favoritas"),
    ("categorias",  ICONES["categorias"], "Categorias"),
    ("backup",      ICONES["backup"],     "Backup"),
]


class Sidebar(ctk.CTkFrame):
    """
    Painel lateral de navegação.
    ao_navegar_cb(chave: str) é chamado quando um item é clicado.
    """

    def __init__(self, parent, ao_navegar_cb, **kwargs):
        super().__init__(
            parent,
            width=SIDEBAR_LARGURA,
            fg_color=CORES["bg_sidebar"],
            corner_radius=0,
            **kwargs,
        )
        self.grid_propagate(False)
        self._ao_navegar   = ao_navegar_cb
        self._ativo        = "dashboard"
        self._botoes: dict[str, ctk.CTkButton] = {}
        self._construir()

    # ── Público ──────────────────────────────────────────────────────────────

    def marcar_ativo(self, chave: str):
        """Destaca o item de menu correspondente à tela ativa."""
        self._ativo = chave
        for k, btn in self._botoes.items():
            if k == chave:
                btn.configure(
                    fg_color=CORES["sidebar_item_bg_ativo"],
                    text_color=CORES["sidebar_item_ativo"],
                    font=FONTES["corpo_negrito"],
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=CORES["sidebar_item_normal"],
                    font=FONTES["corpo"],
                )

    # ── Construção ───────────────────────────────────────────────────────────

    def _construir(self):
        self.grid_columnconfigure(0, weight=1)

        # ── Logo / nome do app ───────────────────────────────────────────────
        logo_frame = ctk.CTkFrame(self, fg_color="transparent", height=80)
        logo_frame.grid(row=0, column=0, sticky="ew")
        logo_frame.grid_propagate(False)
        logo_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            logo_frame,
            text=ICONES["logo"],
            font=("Segoe UI", 34),
        ).grid(row=0, column=0, pady=(16, 0))

        ctk.CTkLabel(
            logo_frame,
            text="Chef & Receitas",
            font=FONTES["corpo_negrito"],
            text_color=CORES["acento"],
        ).grid(row=1, column=0, pady=(0, 4))

        # Separador
        ctk.CTkFrame(self, fg_color=CORES["borda"], height=1).grid(
            row=1, column=0, sticky="ew", padx=PADDING_PADRAO
        )

        # ── Itens de navegação ───────────────────────────────────────────────
        for i, (chave, icone, rotulo) in enumerate(MENU_ITENS):
            btn = ctk.CTkButton(
                self,
                text=f"  {icone}   {rotulo}",
                font=FONTES["corpo"],
                fg_color="transparent",
                hover_color=CORES["sidebar_item_bg_ativo"],
                text_color=CORES["sidebar_item_normal"],
                anchor="w",
                height=44,
                corner_radius=8,
                command=lambda c=chave: self._clicar(c),
            )
            btn.grid(row=i+2, column=0, sticky="ew",
                     padx=8, pady=2)
            self._botoes[chave] = btn

        # Separador inferior
        ctk.CTkFrame(self, fg_color=CORES["borda"], height=1).grid(
            row=len(MENU_ITENS)+2, column=0, sticky="ew",
            padx=PADDING_PADRAO, pady=8
        )

        # ── Rodapé da sidebar ────────────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text="v1.0.0",
            font=FONTES["micro"],
            text_color=CORES["texto_desabilitado"],
        ).grid(row=99, column=0, pady=(0, 12), sticky="s")
        self.grid_rowconfigure(99, weight=1)

        # Seleciona o item inicial
        self.marcar_ativo("dashboard")

    def _clicar(self, chave: str):
        self.marcar_ativo(chave)
        self._ao_navegar(chave)

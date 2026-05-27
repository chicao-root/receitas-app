"""
interface/telas/dashboard.py
-----------------------------
Tela inicial do aplicativo com estatísticas e receitas recentes.
"""

import customtkinter as ctk
from interface.estilos.tema import CORES, FONTES, ICONES, PADDING_PADRAO, CARD_RAIO
from banco.receitas import estatisticas


class TelaDashboard(ctk.CTkFrame):
    """Painel de boas-vindas com indicadores rápidos."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=CORES["bg_janela"], **kwargs)
        self._stat_labels: dict[str, ctk.CTkLabel] = {}
        self._frame_recentes: ctk.CTkFrame | None = None
        self._construir()

    # ── Público ─────────────────────────────────────────────────────────────

    def atualizar(self):
        """Atualiza apenas os dados dinâmicos sem recriar toda a hierarquia."""
        dados = estatisticas()

        for chave, valor in [
            ("total_receitas",   str(dados["total_receitas"])),
            ("total_favoritas",  str(dados["total_favoritas"])),
            ("total_categorias", str(dados["total_categorias"])),
        ]:
            if chave in self._stat_labels:
                self._stat_labels[chave].configure(text=valor)

        self._renderizar_recentes(dados["receitas_recentes"])

    # ── Construção ──────────────────────────────────────────────────────────

    def _construir(self):
        dados = estatisticas()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── Cabeçalho ───────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=PADDING_PADRAO*2, pady=(PADDING_PADRAO*2, 0))

        ctk.CTkLabel(
            header,
            text=f"{ICONES['logo']}  Chef & Receitas",
            font=FONTES["titulo_tela"],
            text_color=CORES["acento"],
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="Bem-vindo ao seu livro de receitas digital",
            font=FONTES["corpo"],
            text_color=CORES["texto_secundario"],
        ).pack(side="left", padx=(16, 0))

        # ── Cards de estatísticas ────────────────────────────────────────────
        frame_stats = ctk.CTkFrame(self, fg_color="transparent")
        frame_stats.grid(row=1, column=0, sticky="ew", padx=PADDING_PADRAO*2, pady=PADDING_PADRAO)
        frame_stats.grid_columnconfigure((0, 1, 2), weight=1)

        for col, (chave, icone, rotulo, cor) in enumerate([
            ("total_receitas",   ICONES["receitas"],   "Receitas",   CORES["info"]),
            ("total_favoritas",  ICONES["favoritas"],  "Favoritas",  CORES["acento"]),
            ("total_categorias", ICONES["categorias"], "Categorias", CORES["sucesso"]),
        ]):
            lbl = self._card_stat(frame_stats, col, icone, str(dados[chave]), rotulo, cor)
            self._stat_labels[chave] = lbl

        # ── Receitas recentes ────────────────────────────────────────────────
        self._frame_recentes = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=CARD_RAIO)
        self._frame_recentes.grid(row=2, column=0, sticky="nsew", padx=PADDING_PADRAO*2, pady=(0, PADDING_PADRAO*2))
        self._frame_recentes.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self._frame_recentes,
            text="📋  Adicionadas Recentemente",
            font=FONTES["subtitulo"],
            text_color=CORES["texto_primario"],
        ).grid(row=0, column=0, sticky="w", padx=PADDING_PADRAO, pady=(PADDING_PADRAO, 8))

        self._renderizar_recentes(dados["receitas_recentes"])

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _card_stat(self, parent, col, icone, valor, label, cor_valor) -> ctk.CTkLabel:
        card = ctk.CTkFrame(parent, fg_color=CORES["bg_card"], corner_radius=CARD_RAIO)
        card.grid(row=0, column=col, sticky="ew", padx=8, pady=4)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(card, text=icone, font=("Segoe UI", 28)).grid(row=0, column=0, pady=(16, 4))
        lbl_valor = ctk.CTkLabel(card, text=valor, font=FONTES["stat"], text_color=cor_valor)
        lbl_valor.grid(row=1, column=0)
        ctk.CTkLabel(card, text=label, font=FONTES["stat_label"],
                     text_color=CORES["texto_secundario"]).grid(row=2, column=0, pady=(0, 16))
        return lbl_valor

    def _renderizar_recentes(self, receitas: list):
        """Reconstrói apenas as linhas de receitas recentes (row > 0)."""
        for w in self._frame_recentes.winfo_children():
            info = w.grid_info()
            if info and int(info.get("row", 0)) > 0:
                w.destroy()

        if receitas:
            for i, rec in enumerate(receitas):
                self._linha_receita(self._frame_recentes, i + 1, rec)
        else:
            ctk.CTkLabel(
                self._frame_recentes,
                text="Nenhuma receita cadastrada ainda.\nClique em '+ Nova Receita' para começar!",
                font=FONTES["corpo"],
                text_color=CORES["texto_secundario"],
                justify="center",
            ).grid(row=1, column=0, pady=40)

    def _linha_receita(self, parent, row, rec):
        bg = CORES["bg_hover"] if row % 2 == 0 else "transparent"
        linha = ctk.CTkFrame(parent, fg_color=bg, corner_radius=6)
        linha.grid(row=row, column=0, sticky="ew", padx=8, pady=2)
        linha.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            linha,
            text=f"  {ICONES['receitas']}",
            font=FONTES["corpo"],
            text_color=CORES["acento"],
            width=40,
        ).grid(row=0, column=0, padx=(8, 0), pady=8)

        ctk.CTkLabel(
            linha,
            text=rec["nome"],
            font=FONTES["corpo_negrito"],
            text_color=CORES["texto_primario"],
            anchor="w",
        ).grid(row=0, column=1, sticky="w", padx=8)

        cat = rec.get("categoria_nome") or "Sem categoria"
        ctk.CTkLabel(
            linha,
            text=cat,
            font=FONTES["micro"],
            text_color=CORES["texto_secundario"],
        ).grid(row=0, column=2, padx=(0, 16))

"""
interface/telas/categorias.py
--------------------------------
Tela de gerenciamento de categorias (criar, editar, excluir).
"""

import customtkinter as ctk
from tkinter import messagebox, simpledialog
from interface.estilos.tema import CORES, FONTES, ICONES, PADDING_PADRAO, CARD_RAIO, BOTAO_RAIO, habilitar_scroll_mouse
import banco.categorias as dao_cat


class TelaCategorias(ctk.CTkFrame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=CORES["bg_janela"], **kwargs)
        self._construir()

    def atualizar(self):
        self._renderizar()

    # ── Construção ────────────────────────────────────────────────────────────

    def _construir(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=0, height=56)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text=f"{ICONES['categorias']}  Categorias",
                     font=FONTES["titulo_tela"], text_color=CORES["texto_primario"]
                     ).grid(row=0, column=0, padx=PADDING_PADRAO, pady=16)

        ctk.CTkButton(
            header, text=f"{ICONES['adicionar']}  Nova Categoria",
            font=FONTES["botao"], fg_color=CORES["acento"],
            hover_color=CORES["acento_hover"], text_color="#000000",
            corner_radius=BOTAO_RAIO, width=170,
            command=self._nova_categoria,
        ).grid(row=0, column=2, padx=PADDING_PADRAO, pady=12)

        # Scroll de cards
        self._scroll = ctk.CTkScrollableFrame(self, fg_color=CORES["bg_janela"])
        self._scroll.grid(row=1, column=0, sticky="nsew", padx=PADDING_PADRAO, pady=PADDING_PADRAO)
        self._scroll.grid_columnconfigure((0,1,2), weight=1)
        habilitar_scroll_mouse(self._scroll)

        self._renderizar()

    def _renderizar(self):
        for w in self._scroll.winfo_children():
            w.destroy()

        cats = dao_cat.listar_categorias()
        totais = dao_cat.total_receitas_por_categoria()

        if not cats:
            ctk.CTkLabel(self._scroll, text="Nenhuma categoria cadastrada.",
                         font=FONTES["corpo"], text_color=CORES["texto_secundario"]
                         ).grid(row=0, column=0, columnspan=3, pady=60)
            return

        for i, cat in enumerate(cats):
            linha = i // 3
            col   = i %  3
            self._card_categoria(self._scroll, cat, totais.get(cat["id"], 0), linha, col)

    # ── Card ──────────────────────────────────────────────────────────────────

    def _card_categoria(self, parent, cat, total_receitas, linha, col):
        card = ctk.CTkFrame(parent, fg_color=CORES["bg_card"], corner_radius=CARD_RAIO)
        card.grid(row=linha, column=col, padx=8, pady=8, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        # Faixa colorida
        faixa = ctk.CTkFrame(card, fg_color=cat["cor"], height=8, corner_radius=0)
        faixa.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Corpo
        corpo = ctk.CTkFrame(card, fg_color="transparent")
        corpo.grid(row=1, column=0, sticky="ew", padx=12, pady=10)
        corpo.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(corpo, text=cat["nome"], font=FONTES["subtitulo"],
                     text_color=CORES["texto_primario"], anchor="w").grid(row=0, column=0, sticky="w")

        desc = cat.get("descricao") or "Sem descrição"
        ctk.CTkLabel(corpo, text=desc, font=FONTES["micro"],
                     text_color=CORES["texto_secundario"], anchor="w", wraplength=150
                     ).grid(row=1, column=0, sticky="w", pady=(2,8))

        ctk.CTkLabel(corpo, text=f"🍽️  {total_receitas} receita(s)",
                     font=FONTES["micro"], text_color=cat["cor"]
                     ).grid(row=2, column=0, sticky="w")

        # Botões
        btns = ctk.CTkFrame(card, fg_color=CORES["bg_hover"], corner_radius=0)
        btns.grid(row=2, column=0, sticky="ew")

        ctk.CTkButton(btns, text="✏️ Editar", font=FONTES["micro"],
                      fg_color="transparent", hover_color=CORES["bg_card"],
                      text_color=CORES["acento"], height=28, corner_radius=0,
                      command=lambda c=cat: self._editar_categoria(c)).pack(side="left", expand=True, fill="x")

        ctk.CTkButton(btns, text="🗑️ Excluir", font=FONTES["micro"],
                      fg_color="transparent", hover_color=CORES["bg_card"],
                      text_color=CORES["erro"], height=28, corner_radius=0,
                      command=lambda c=cat: self._excluir_categoria(c)).pack(side="left", expand=True, fill="x")

    # ── Ações ─────────────────────────────────────────────────────────────────

    def _nova_categoria(self):
        FormCategoria(self, ao_salvar_cb=self._renderizar)

    def _editar_categoria(self, cat: dict):
        FormCategoria(self, categoria=cat, ao_salvar_cb=self._renderizar)

    def _excluir_categoria(self, cat: dict):
        if not messagebox.askyesno("Confirmar",
            f"Excluir a categoria '{cat['nome']}'?\nAs receitas associadas ficarão sem categoria."):
            return
        try:
            dao_cat.excluir_categoria(cat["id"])
            self._renderizar()
        except Exception as e:
            messagebox.showerror("Erro", str(e))


# ════════════════════════════════════════════════════════════════════════════
#  Form inline (Toplevel simples)
# ════════════════════════════════════════════════════════════════════════════

CORES_DISPONIVEIS = [
    "#E8A427", "#F4A261", "#E76F51", "#2A9D8F", "#264653",
    "#457B9D", "#9B5DE5", "#52B788", "#E9C46A", "#F72585",
    "#4CC9F0", "#FF6B6B",
]


class FormCategoria(ctk.CTkToplevel):

    def __init__(self, parent, categoria=None, ao_salvar_cb=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._categoria  = categoria
        self._ao_salvar  = ao_salvar_cb
        self._cor_selecionada = categoria["cor"] if categoria else CORES_DISPONIVEIS[0]

        titulo = "Editar Categoria" if categoria else "Nova Categoria"
        self.title(titulo)
        self.geometry("420x380")
        self.resizable(False, False)
        self.configure(fg_color=CORES["bg_janela"])
        self.after(200, self._ativar_modal)

        self._construir()

    def _ativar_modal(self):
        self.lift()
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))
        self.grab_set()
        self.focus_force()

    def _construir(self):
        self.grid_columnconfigure(0, weight=1)

        p = PADDING_PADRAO

        ctk.CTkLabel(self, text="Nome", font=FONTES["pequena"],
                     text_color=CORES["texto_secundario"], anchor="w").grid(
                         row=0, column=0, sticky="w", padx=p, pady=(p,2))
        self._ent_nome = ctk.CTkEntry(
            self, font=FONTES["input"], fg_color=CORES["bg_input"],
            border_color=CORES["borda"], text_color=CORES["texto_primario"], corner_radius=8,
        )
        self._ent_nome.grid(row=1, column=0, sticky="ew", padx=p)
        if self._categoria:
            self._ent_nome.insert(0, self._categoria["nome"])

        ctk.CTkLabel(self, text="Descrição (opcional)", font=FONTES["pequena"],
                     text_color=CORES["texto_secundario"], anchor="w").grid(
                         row=2, column=0, sticky="w", padx=p, pady=(10,2))
        self._ent_desc = ctk.CTkEntry(
            self, font=FONTES["input"], fg_color=CORES["bg_input"],
            border_color=CORES["borda"], text_color=CORES["texto_primario"], corner_radius=8,
        )
        self._ent_desc.grid(row=3, column=0, sticky="ew", padx=p)
        if self._categoria and self._categoria.get("descricao"):
            self._ent_desc.insert(0, self._categoria["descricao"])

        ctk.CTkLabel(self, text="Cor", font=FONTES["pequena"],
                     text_color=CORES["texto_secundario"], anchor="w").grid(
                         row=4, column=0, sticky="w", padx=p, pady=(10,4))

        frame_cores = ctk.CTkFrame(self, fg_color="transparent")
        frame_cores.grid(row=5, column=0, sticky="ew", padx=p)

        for i, cor in enumerate(CORES_DISPONIVEIS):
            borda = 3 if cor == self._cor_selecionada else 0
            btn = ctk.CTkButton(
                frame_cores, text="", width=32, height=32,
                fg_color=cor, hover_color=cor, corner_radius=16,
                border_width=borda, border_color=CORES["texto_primario"],
                command=lambda c=cor: self._selecionar_cor(c),
            )
            btn.grid(row=0, column=i, padx=3)

        # Pré-visualização
        self._lbl_preview = ctk.CTkLabel(
            self, text=f"  Cor selecionada", font=FONTES["pequena"],
            fg_color=self._cor_selecionada, corner_radius=6,
            text_color="#000000", width=150, height=28,
        )
        self._lbl_preview.grid(row=6, column=0, pady=10)

        # Botões
        frame_btns = ctk.CTkFrame(self, fg_color="transparent")
        frame_btns.grid(row=7, column=0, pady=p)

        ctk.CTkButton(frame_btns, text="Cancelar", font=FONTES["botao"],
                      fg_color=CORES["bg_input"], hover_color=CORES["bg_hover"],
                      text_color=CORES["texto_primario"], corner_radius=8, width=110,
                      command=self.destroy).pack(side="left", padx=6)

        ctk.CTkButton(frame_btns, text="Salvar", font=FONTES["botao"],
                      fg_color=CORES["acento"], hover_color=CORES["acento_hover"],
                      text_color="#000000", corner_radius=8, width=110,
                      command=self._salvar).pack(side="left", padx=6)

    def _selecionar_cor(self, cor):
        self._cor_selecionada = cor
        self._lbl_preview.configure(fg_color=cor)

    def _salvar(self):
        nome  = self._ent_nome.get().strip()
        desc  = self._ent_desc.get().strip()
        cor   = self._cor_selecionada

        try:
            if self._categoria:
                dao_cat.atualizar_categoria(self._categoria["id"], nome, desc, cor)
                messagebox.showinfo("Sucesso", "✅ Categoria atualizada!")
            else:
                dao_cat.criar_categoria(nome, desc, cor)
                messagebox.showinfo("Sucesso", "✅ Categoria criada!")

            if self._ao_salvar:
                self._ao_salvar()
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Campo inválido", str(e))
        except Exception as e:
            messagebox.showerror("Erro", str(e))

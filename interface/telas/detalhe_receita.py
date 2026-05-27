"""
interface/telas/detalhe_receita.py
------------------------------------
Visualização completa de uma receita com ações rápidas.
"""

from pathlib import Path
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
from interface.estilos.tema import CORES, FONTES, ICONES, PADDING_PADRAO, CARD_RAIO, BOTAO_RAIO, habilitar_scroll_mouse
import banco.receitas as dao_rec


class DetalheReceita(ctk.CTkToplevel):
    """Janela de visualização detalhada de uma receita."""

    def __init__(self, parent, receita_id: int, ao_editar_cb=None, ao_excluir_cb=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._receita_id  = receita_id
        self._ao_editar   = ao_editar_cb
        self._ao_excluir  = ao_excluir_cb

        self.title("Detalhes da Receita")
        self.geometry("800x620")
        self.resizable(True, True)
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
        rec = dao_rec.buscar_receita_por_id(self._receita_id)
        if not rec:
            ctk.CTkLabel(self, text="Receita não encontrada.").pack(pady=40)
            return

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ── Header ────────────────────────────────────────────────────────────
        cor_cat = rec.get("categoria_cor") or CORES["acento"]
        header = ctk.CTkFrame(self, fg_color=cor_cat, corner_radius=0, height=60)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text=f"{'⭐  ' if rec['favorita'] else ''}{rec['nome']}",
            font=FONTES["titulo_tela"], text_color="#000000",
        ).grid(row=0, column=0, sticky="w", padx=PADDING_PADRAO, pady=16)

        cat_nome = rec.get("categoria_nome") or "Sem categoria"
        ctk.CTkLabel(header, text=cat_nome, font=FONTES["pequena"],
                     text_color="#000000").grid(row=0, column=1, padx=PADDING_PADRAO)

        # ── Corpo ─────────────────────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color=CORES["bg_janela"])
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure((0, 1), weight=1)
        habilitar_scroll_mouse(scroll)

        r = 0  # contador de linhas no scroll

        # Foto (se o arquivo existir)
        foto_path = rec.get("foto_path")
        if foto_path and Path(foto_path).exists():
            try:
                img = Image.open(foto_path)
                img.thumbnail((320, 240))
                self._foto_img = ctk.CTkImage(img, size=img.size)
                ctk.CTkLabel(scroll, image=self._foto_img, text="").grid(
                    row=r, column=0, columnspan=2, pady=(PADDING_PADRAO, 0))
                r += 1
            except Exception:
                pass

        # Meta info
        meta = ctk.CTkFrame(scroll, fg_color=CORES["bg_card"], corner_radius=CARD_RAIO)
        meta.grid(row=r, column=0, columnspan=2, sticky="ew", padx=PADDING_PADRAO, pady=PADDING_PADRAO)
        meta.grid_columnconfigure((0, 1, 2), weight=1)
        r += 1

        self._meta_item(meta, 0, "⏱️ Tempo", f"{rec['tempo_preparo']} min" if rec['tempo_preparo'] else "—")
        self._meta_item(meta, 1, "🍴 Rendimento", rec.get("rendimento") or "—")
        self._meta_item(meta, 2, "📅 Cadastrada em", (rec.get("criada_em") or "")[:10])

        # Ingredientes
        self._secao(scroll, r, "🧂 Ingredientes"); r += 1
        self._texto_conteudo(scroll, r, rec.get("ingredientes") or "—"); r += 1

        # Modo de preparo
        self._secao(scroll, r, "👨‍🍳 Modo de Preparo"); r += 1
        self._texto_conteudo(scroll, r, rec.get("modo_preparo") or "—"); r += 1

        # Observações
        if rec.get("observacoes"):
            self._secao(scroll, r, "💡 Observações"); r += 1
            self._texto_conteudo(scroll, r, rec["observacoes"]); r += 1

        # ── Botões ────────────────────────────────────────────────────────────
        btns = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=0, height=60)
        btns.grid(row=2, column=0, sticky="ew")
        btns.grid_propagate(False)
        btns.grid_columnconfigure(0, weight=1)

        acoes = [
            (f"{ICONES['editar']}  Editar",     self._editar,        CORES["acento"],   "#000"),
            (f"{ICONES['duplicar']}  Duplicar",  self._duplicar,      CORES["info"],     "#fff"),
            (f"{ICONES['pdf']}  PDF",            self._exportar_pdf,  CORES["sucesso"],  "#fff"),
            (f"{ICONES['imprimir']}  Imprimir",  self._imprimir,      CORES["aviso"],    "#000"),
            (f"{ICONES['excluir']}  Excluir",    self._excluir,       CORES["erro"],     "#fff"),
            ("✕  Fechar",                         self.destroy,        CORES["bg_input"], CORES["texto_primario"]),
        ]
        for i, (txt, cmd, bg, fg) in enumerate(acoes):
            ctk.CTkButton(
                btns, text=txt, font=FONTES["botao"],
                fg_color=bg, hover_color=CORES["bg_hover"],
                text_color=fg, corner_radius=BOTAO_RAIO, width=115,
                command=cmd,
            ).grid(row=0, column=i + 1, padx=4, pady=12)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _meta_item(self, parent, col, label, valor):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid(row=0, column=col, padx=16, pady=12)
        ctk.CTkLabel(f, text=label, font=FONTES["micro"],
                     text_color=CORES["texto_secundario"]).pack()
        ctk.CTkLabel(f, text=valor, font=FONTES["corpo_negrito"],
                     text_color=CORES["texto_primario"]).pack()

    def _secao(self, parent, row, titulo):
        ctk.CTkLabel(
            parent, text=titulo, font=FONTES["subtitulo"],
            text_color=CORES["acento"], anchor="w",
        ).grid(row=row, column=0, columnspan=2, sticky="w",
               padx=PADDING_PADRAO, pady=(PADDING_PADRAO, 4))

    def _texto_conteudo(self, parent, row, texto):
        ctk.CTkLabel(
            parent, text=texto, font=FONTES["corpo"],
            text_color=CORES["texto_primario"],
            anchor="nw", justify="left", wraplength=700,
        ).grid(row=row, column=0, columnspan=2, sticky="ew",
               padx=PADDING_PADRAO, pady=(0, 4))

    # ── Ações ─────────────────────────────────────────────────────────────────

    def _editar(self):
        self.destroy()
        if self._ao_editar:
            self._ao_editar(self._receita_id)

    def _duplicar(self):
        try:
            novo_id = dao_rec.duplicar_receita(self._receita_id)
            messagebox.showinfo("Sucesso", f"✅ Receita duplicada com sucesso! (ID: {novo_id})")
            if self._ao_excluir:
                self._ao_excluir()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _exportar_pdf(self):
        from interface.telas.exportar import exportar_pdf
        try:
            exportar_pdf(self._receita_id)
        except Exception as e:
            messagebox.showerror("Erro ao gerar PDF", str(e))

    def _imprimir(self):
        from interface.telas.exportar import imprimir_receita
        try:
            imprimir_receita(self._receita_id)
        except Exception as e:
            messagebox.showerror("Erro ao imprimir", str(e))

    def _excluir(self):
        rec = dao_rec.buscar_receita_por_id(self._receita_id)
        nome = rec["nome"] if rec else "esta receita"
        if not messagebox.askyesno("Confirmar exclusão",
                                   f"Deseja realmente excluir '{nome}'?\nEsta ação não pode ser desfeita."):
            return
        try:
            dao_rec.excluir_receita(self._receita_id)
            messagebox.showinfo("Sucesso", "✅ Receita excluída.")
            if self._ao_excluir:
                self._ao_excluir()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

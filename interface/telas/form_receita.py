"""
interface/telas/form_receita.py
---------------------------------
Formulário completo para criar e editar receitas.
Exibido como janela Toplevel para não substituir o conteúdo principal.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from interface.estilos.tema import CORES, FONTES, ICONES, PADDING_PADRAO, CARD_RAIO, BOTAO_RAIO, habilitar_scroll_mouse
import banco.receitas   as dao_rec
import banco.categorias as dao_cat


class FormReceita(ctk.CTkToplevel):
    """
    Janela modal para criação / edição de receita.
    receita_id=None → criar nova; receita_id=int → editar existente.
    ao_salvar_cb é chamado após salvar com sucesso.
    """

    def __init__(self, parent, receita_id=None, ao_salvar_cb=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._receita_id  = receita_id
        self._ao_salvar   = ao_salvar_cb
        self._foto_path   = None

        # Configuração da janela
        titulo = "Editar Receita" if receita_id else "Nova Receita"
        self.title(f"{ICONES['receitas']}  {titulo}")
        self.geometry("860x700")
        self.resizable(True, True)
        self.configure(fg_color=CORES["bg_janela"])
        self.after(200, self._ativar_modal)

        self._categorias = dao_cat.listar_categorias()
        self._mapa_cat   = {c["nome"]: c["id"] for c in self._categorias}
        self._mapa_cat["Sem categoria"] = None

        self._construir()

        # Se editando, preenche os campos
        if receita_id:
            self._carregar_receita(receita_id)

    def _ativar_modal(self):
        self.lift()
        self.attributes("-topmost", True)
        self.after(100, lambda: self.attributes("-topmost", False))
        self.grab_set()
        self.focus_force()

    # ── Construção ────────────────────────────────────────────────────────────

    def _construir(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ── Header ────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=0, height=56)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        titulo = "Editar Receita" if self._receita_id else "Nova Receita"
        ctk.CTkLabel(header, text=f"{ICONES['receitas']}  {titulo}",
                     font=FONTES["titulo_tela"], text_color=CORES["acento"]).grid(
                         row=0, column=0, padx=PADDING_PADRAO, pady=16)

        # ── Corpo (scroll) ────────────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color=CORES["bg_janela"])
        scroll.grid(row=1, column=0, sticky="nsew")
        scroll.grid_columnconfigure((0,1), weight=1)
        habilitar_scroll_mouse(scroll)

        # ── Linha 1: Nome + Categoria ─────────────────────────────────────────
        self._lbl_campo(scroll, "Nome da Receita *", 0, 0)
        self._ent_nome = self._entry(scroll, 1, 0)

        self._lbl_campo(scroll, "Categoria", 0, 1)
        nomes_cat = ["Sem categoria"] + [c["nome"] for c in self._categorias]
        self._var_cat = ctk.StringVar(value="Sem categoria")
        self._combo_cat = ctk.CTkComboBox(
            scroll, values=nomes_cat, variable=self._var_cat,
            font=FONTES["input"], fg_color=CORES["bg_input"],
            button_color=CORES["acento"], border_color=CORES["borda"],
            text_color=CORES["texto_primario"], corner_radius=BOTAO_RAIO,
        )
        self._combo_cat.grid(row=1, column=1, sticky="ew", padx=8, pady=(0,8))

        # ── Linha 2: Tempo + Rendimento + Favorita ────────────────────────────
        frame_meta = ctk.CTkFrame(scroll, fg_color="transparent")
        frame_meta.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=(4,0))
        frame_meta.grid_columnconfigure((0,1,2,3), weight=1)

        self._lbl_campo(frame_meta, "Tempo de Preparo (min)", 0, 0, padx=(0,4))
        self._ent_tempo = self._entry(frame_meta, 1, 0, padx=(0,4))

        self._lbl_campo(frame_meta, "Rendimento / Porções", 0, 1, padx=(4,4))
        self._ent_rend = self._entry(frame_meta, 1, 1, padx=(4,4))

        self._var_fav = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            frame_meta, text="⭐ Marcar como Favorita",
            variable=self._var_fav, font=FONTES["corpo"],
            text_color=CORES["texto_primario"],
            fg_color=CORES["acento"], hover_color=CORES["acento_hover"],
        ).grid(row=0, column=2, rowspan=2, padx=(16,0), sticky="w")

        # Foto
        frame_foto = ctk.CTkFrame(frame_meta, fg_color="transparent")
        frame_foto.grid(row=0, column=3, rowspan=2, padx=(16,0), sticky="e")

        self._lbl_foto = ctk.CTkLabel(
            frame_foto, text=f"{ICONES['foto']}  Sem foto", font=FONTES["micro"],
            text_color=CORES["texto_secundario"],
        )
        self._lbl_foto.pack()

        ctk.CTkButton(
            frame_foto, text="Escolher Foto", font=FONTES["micro"],
            fg_color=CORES["bg_input"], hover_color=CORES["bg_hover"],
            text_color=CORES["texto_primario"], corner_radius=BOTAO_RAIO, height=28,
            command=self._selecionar_foto,
        ).pack(pady=(4,0))

        # ── Ingredientes ──────────────────────────────────────────────────────
        self._lbl_campo(scroll, "Ingredientes *  (um por linha)", 3, 0, colspan=2)
        self._txt_ing = self._textbox(scroll, 4, height=140)

        # ── Modo de preparo ───────────────────────────────────────────────────
        self._lbl_campo(scroll, "Modo de Preparo *", 5, 0, colspan=2)
        self._txt_prep = self._textbox(scroll, 6, height=200)

        # ── Observações ───────────────────────────────────────────────────────
        self._lbl_campo(scroll, "Observações / Dicas", 7, 0, colspan=2)
        self._txt_obs = self._textbox(scroll, 8, height=80)

        # ── Botões ────────────────────────────────────────────────────────────
        frame_btns = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=0, height=60)
        frame_btns.grid(row=2, column=0, sticky="ew")
        frame_btns.grid_propagate(False)
        frame_btns.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(
            frame_btns, text=f"{ICONES['cancelar']}  Cancelar",
            font=FONTES["botao"], fg_color=CORES["bg_input"],
            hover_color=CORES["bg_hover"], text_color=CORES["texto_primario"],
            corner_radius=BOTAO_RAIO, width=130,
            command=self.destroy,
        ).grid(row=0, column=1, padx=8, pady=12)

        ctk.CTkButton(
            frame_btns, text=f"{ICONES['salvar']}  Salvar Receita",
            font=FONTES["botao"], fg_color=CORES["acento"],
            hover_color=CORES["acento_hover"], text_color="#000000",
            corner_radius=BOTAO_RAIO, width=160,
            command=self._salvar,
        ).grid(row=0, column=2, padx=(0, PADDING_PADRAO), pady=12)

    # ── Helpers de construção ─────────────────────────────────────────────────

    def _lbl_campo(self, parent, texto, row, col, padx=8, colspan=1):
        ctk.CTkLabel(parent, text=texto, font=FONTES["pequena"],
                     text_color=CORES["texto_secundario"], anchor="w").grid(
                         row=row, column=col, columnspan=colspan,
                         sticky="w", padx=padx, pady=(10, 2))

    def _entry(self, parent, row, col, padx=8):
        ent = ctk.CTkEntry(
            parent, font=FONTES["input"], fg_color=CORES["bg_input"],
            border_color=CORES["borda"], text_color=CORES["texto_primario"],
            corner_radius=BOTAO_RAIO,
        )
        ent.grid(row=row, column=col, sticky="ew", padx=padx, pady=(0,4))
        return ent

    def _textbox(self, parent, row, height=120):
        txt = ctk.CTkTextbox(
            parent, font=FONTES["input"], fg_color=CORES["bg_input"],
            border_color=CORES["borda"], text_color=CORES["texto_primario"],
            corner_radius=BOTAO_RAIO, height=height, border_width=1,
        )
        txt.grid(row=row, column=0, columnspan=2, sticky="ew", padx=8, pady=(0,4))
        return txt

    # ── Lógica ────────────────────────────────────────────────────────────────

    def _selecionar_foto(self):
        path = filedialog.askopenfilename(
            title="Selecionar Foto",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp *.bmp"), ("Todos", "*.*")],
        )
        if path:
            self._foto_path = path
            nome = path.split("/")[-1][:30]
            self._lbl_foto.configure(text=f"📷 {nome}", text_color=CORES["sucesso"])

    def _carregar_receita(self, receita_id: int):
        rec = dao_rec.buscar_receita_por_id(receita_id)
        if not rec:
            return

        self._ent_nome.insert(0, rec["nome"])
        self._ent_tempo.insert(0, str(rec["tempo_preparo"] or ""))
        self._ent_rend.insert(0, rec["rendimento"] or "")
        self._var_fav.set(bool(rec["favorita"]))
        self._foto_path = rec.get("foto_path")

        if rec.get("categoria_nome"):
            self._var_cat.set(rec["categoria_nome"])

        if rec.get("ingredientes"):
            self._txt_ing.insert("0.0", rec["ingredientes"])
        if rec.get("modo_preparo"):
            self._txt_prep.insert("0.0", rec["modo_preparo"])
        if rec.get("observacoes"):
            self._txt_obs.insert("0.0", rec["observacoes"])

        if self._foto_path:
            nome = self._foto_path.split("/")[-1][:30]
            self._lbl_foto.configure(text=f"📷 {nome}", text_color=CORES["sucesso"])

    def _salvar(self):
        tempo_str = self._ent_tempo.get().strip()
        if tempo_str and not tempo_str.isdigit():
            messagebox.showerror("Campo inválido", "O campo 'Tempo de Preparo' deve ser um número inteiro (ex: 30).")
            return

        dados = {
            "nome":         self._ent_nome.get().strip(),
            "categoria_id": self._mapa_cat.get(self._var_cat.get()),
            "ingredientes": self._txt_ing.get("0.0", "end").strip(),
            "modo_preparo": self._txt_prep.get("0.0", "end").strip(),
            "tempo_preparo": tempo_str or "0",
            "rendimento":   self._ent_rend.get().strip(),
            "observacoes":  self._txt_obs.get("0.0", "end").strip(),
            "foto_path":    self._foto_path,
            "favorita":     int(self._var_fav.get()),
        }

        try:
            if self._receita_id:
                dao_rec.atualizar_receita(self._receita_id, dados)
                messagebox.showinfo("Sucesso", "✅ Receita atualizada com sucesso!")
            else:
                dao_rec.criar_receita(dados)
                messagebox.showinfo("Sucesso", "✅ Receita cadastrada com sucesso!")

            if self._ao_salvar:
                self._ao_salvar()
            self.destroy()

        except ValueError as e:
            messagebox.showerror("Campo inválido", str(e))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar receita:\n{e}")

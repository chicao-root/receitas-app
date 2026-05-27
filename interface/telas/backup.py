"""
interface/telas/backup.py
---------------------------
Tela de backup manual/automático e restauração do banco SQLite.
"""

import shutil
import threading
from pathlib import Path
from datetime import datetime
from tkinter import messagebox, filedialog
import customtkinter as ctk
from interface.estilos.tema import CORES, FONTES, ICONES, PADDING_PADRAO, CARD_RAIO, BOTAO_RAIO, habilitar_scroll_mouse

BASE_DIR    = Path(__file__).resolve().parent.parent.parent
DB_PATH     = BASE_DIR / "receitas.db"
BACKUP_DIR  = BASE_DIR / "backups"
BACKUP_DIR.mkdir(exist_ok=True)


# ════════════════════════════════════════════════════════════════════════════
#  Funções de backup (independentes da interface)
# ════════════════════════════════════════════════════════════════════════════

def realizar_backup(destino: str = None) -> str:
    """
    Copia o arquivo .db para a pasta de backups (ou para `destino`).
    Retorna o caminho do arquivo gerado.
    """
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    nome = f"receitas_backup_{ts}.db"

    if destino is None:
        destino = str(BACKUP_DIR / nome)

    shutil.copy2(str(DB_PATH), destino)
    return destino


def restaurar_backup(origem: str):
    """Substitui o banco atual pelo arquivo de backup informado."""
    if not Path(origem).exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {origem}")

    # Salva backup de segurança antes de restaurar
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    seg = str(BACKUP_DIR / f"receitas_antes_restauracao_{ts}.db")
    shutil.copy2(str(DB_PATH), seg)

    shutil.copy2(origem, str(DB_PATH))


def listar_backups() -> list[dict]:
    """Retorna lista de dicts com info dos backups existentes."""
    arquivos = sorted(BACKUP_DIR.glob("*.db"), reverse=True)
    resultado = []
    for arq in arquivos:
        stat = arq.stat()
        resultado.append({
            "nome":    arq.name,
            "caminho": str(arq),
            "tamanho": stat.st_size,
            "data":    datetime.fromtimestamp(stat.st_mtime).strftime("%d/%m/%Y %H:%M"),
        })
    return resultado


# ════════════════════════════════════════════════════════════════════════════
#  Tela de Backup
# ════════════════════════════════════════════════════════════════════════════

class TelaBackup(ctk.CTkFrame):

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=CORES["bg_janela"], **kwargs)
        self._auto_ativo  = False
        self._auto_thread: threading.Timer = None
        self._construir()

    def atualizar(self):
        self._renderizar_lista()

    def _construir(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # ── Header ────────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=0, height=56)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text=f"{ICONES['backup']}  Backup & Restauração",
                     font=FONTES["titulo_tela"], text_color=CORES["texto_primario"]
                     ).grid(row=0, column=0, padx=PADDING_PADRAO, pady=16)

        # ── Painel de ações ───────────────────────────────────────────────────
        painel = ctk.CTkFrame(self, fg_color=CORES["bg_card"], corner_radius=CARD_RAIO)
        painel.grid(row=1, column=0, sticky="ew", padx=PADDING_PADRAO, pady=PADDING_PADRAO)
        painel.grid_columnconfigure((0,1,2,3), weight=1)

        acoes = [
            (f"{ICONES['backup']}  Fazer Backup", self._backup_manual,   CORES["acento"],   "#000"),
            ("📂  Escolher Destino",               self._backup_destino,  CORES["info"],     "#fff"),
            (f"{ICONES['restaurar']}  Restaurar",  self._restaurar,       CORES["aviso"],    "#000"),
            ("📋  Abrir Pasta",                    self._abrir_pasta,     CORES["bg_input"], CORES["texto_primario"]),
        ]
        for col, (txt, cmd, bg, fg) in enumerate(acoes):
            ctk.CTkButton(painel, text=txt, font=FONTES["botao"],
                          fg_color=bg, hover_color=CORES["bg_hover"],
                          text_color=fg, corner_radius=BOTAO_RAIO, height=42,
                          command=cmd).grid(row=0, column=col, padx=10, pady=16, sticky="ew")

        # Backup automático
        self._var_auto = ctk.BooleanVar(value=False)
        frame_auto = ctk.CTkFrame(painel, fg_color="transparent")
        frame_auto.grid(row=1, column=0, columnspan=4, padx=PADDING_PADRAO, pady=(0, 12))

        ctk.CTkCheckBox(
            frame_auto, text="Backup automático a cada",
            variable=self._var_auto, font=FONTES["corpo"],
            text_color=CORES["texto_primario"],
            fg_color=CORES["acento"], hover_color=CORES["acento_hover"],
            command=self._toggle_auto,
        ).pack(side="left", padx=(0,8))

        self._var_intervalo = ctk.StringVar(value="30")
        ctk.CTkComboBox(
            frame_auto, values=["5","10","15","30","60"],
            variable=self._var_intervalo,
            font=FONTES["pequena"], fg_color=CORES["bg_input"],
            button_color=CORES["acento"], border_color=CORES["borda"],
            text_color=CORES["texto_primario"], width=70,
        ).pack(side="left", padx=4)

        ctk.CTkLabel(frame_auto, text="minutos",
                     font=FONTES["corpo"], text_color=CORES["texto_secundario"]).pack(side="left", padx=4)

        self._lbl_auto_status = ctk.CTkLabel(
            frame_auto, text="● Desativado", font=FONTES["micro"],
            text_color=CORES["texto_secundario"],
        )
        self._lbl_auto_status.pack(side="left", padx=(16,0))

        # ── Lista de backups ──────────────────────────────────────────────────
        ctk.CTkLabel(self, text="Backups Existentes",
                     font=FONTES["subtitulo"], text_color=CORES["texto_primario"]
                     ).grid(row=1, column=0, sticky="sw", padx=PADDING_PADRAO*2, pady=(0,2))

        self._scroll = ctk.CTkScrollableFrame(self, fg_color=CORES["bg_janela"])
        self._scroll.grid(row=2, column=0, sticky="nsew", padx=PADDING_PADRAO, pady=(0, PADDING_PADRAO))
        self._scroll.grid_columnconfigure(0, weight=1)
        habilitar_scroll_mouse(self._scroll)

        self._renderizar_lista()

    def _renderizar_lista(self):
        for w in self._scroll.winfo_children():
            w.destroy()

        backups = listar_backups()

        if not backups:
            ctk.CTkLabel(self._scroll, text="Nenhum backup encontrado.",
                         font=FONTES["corpo"], text_color=CORES["texto_secundario"]
                         ).grid(row=0, column=0, pady=40)
            return

        for i, bk in enumerate(backups):
            bg = CORES["bg_card"] if i % 2 == 0 else CORES["bg_hover"]
            linha = ctk.CTkFrame(self._scroll, fg_color=bg, corner_radius=6)
            linha.grid(row=i, column=0, sticky="ew", padx=4, pady=3)
            linha.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(linha, text=f"💾 {bk['nome']}",
                         font=FONTES["corpo_negrito"], text_color=CORES["texto_primario"],
                         anchor="w").grid(row=0, column=0, sticky="w", padx=12, pady=8)

            ctk.CTkLabel(linha, text=f"{bk['data']}  ·  {bk['tamanho']//1024} KB",
                         font=FONTES["micro"], text_color=CORES["texto_secundario"]
                         ).grid(row=0, column=1, sticky="w", padx=8)

            ctk.CTkButton(linha, text="Restaurar este", font=FONTES["micro"],
                          fg_color=CORES["aviso"], hover_color=CORES["acento_escuro"],
                          text_color="#000000", corner_radius=BOTAO_RAIO, height=28, width=110,
                          command=lambda c=bk["caminho"]: self._restaurar_arquivo(c)
                          ).grid(row=0, column=2, padx=(0,8))

            ctk.CTkButton(linha, text="🗑️", font=FONTES["micro"],
                          fg_color=CORES["erro"], hover_color=CORES["bg_hover"],
                          text_color="#ffffff", corner_radius=BOTAO_RAIO, height=28, width=36,
                          command=lambda c=bk["caminho"]: self._excluir_backup(c)
                          ).grid(row=0, column=3, padx=(0,8))

    # ── Ações ─────────────────────────────────────────────────────────────────

    def _backup_manual(self):
        try:
            caminho = realizar_backup()
            messagebox.showinfo("Backup", f"✅ Backup salvo em:\n{caminho}")
            self._renderizar_lista()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _backup_destino(self):
        destino = filedialog.asksaveasfilename(
            defaultextension=".db",
            initialfile=f"receitas_backup_{datetime.now().strftime('%Y%m%d')}.db",
            filetypes=[("SQLite DB", "*.db"), ("Todos", "*.*")],
            title="Salvar Backup em...",
        )
        if destino:
            try:
                realizar_backup(destino)
                messagebox.showinfo("Backup", f"✅ Backup salvo em:\n{destino}")
            except Exception as e:
                messagebox.showerror("Erro", str(e))

    def _restaurar(self):
        origem = filedialog.askopenfilename(
            initialdir=str(BACKUP_DIR),
            filetypes=[("SQLite DB", "*.db"), ("Todos", "*.*")],
            title="Selecionar Backup para Restaurar",
        )
        if origem:
            self._restaurar_arquivo(origem)

    def _restaurar_arquivo(self, caminho: str):
        if not messagebox.askyesno("Confirmar Restauração",
            "Isso substituirá o banco atual pelo backup selecionado.\n"
            "Um backup de segurança será criado automaticamente.\n\n"
            "Deseja continuar?"):
            return
        try:
            restaurar_backup(caminho)
            messagebox.showinfo("Restaurado", "✅ Backup restaurado com sucesso!\nReinicie o aplicativo para aplicar.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _excluir_backup(self, caminho: str):
        if messagebox.askyesno("Excluir backup", "Deseja excluir este arquivo de backup?"):
            Path(caminho).unlink(missing_ok=True)
            self._renderizar_lista()

    def _abrir_pasta(self):
        import platform, subprocess, os
        sistema = platform.system()
        try:
            if sistema == "Windows":
                os.startfile(str(BACKUP_DIR))
            elif sistema == "Darwin":
                subprocess.run(["open", str(BACKUP_DIR)])
            else:
                subprocess.run(["xdg-open", str(BACKUP_DIR)])
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def _toggle_auto(self):
        if self._var_auto.get():
            self._iniciar_auto()
        else:
            self._parar_auto()

    def _iniciar_auto(self):
        minutos = int(self._var_intervalo.get() or 30)
        self._lbl_auto_status.configure(
            text=f"● Ativo (a cada {minutos} min)", text_color=CORES["sucesso"])
        self._agendar_proximo(minutos * 60)

    def _parar_auto(self):
        if self._auto_thread:
            self._auto_thread.cancel()
            self._auto_thread = None
        self._lbl_auto_status.configure(text="● Desativado", text_color=CORES["texto_secundario"])

    def _agendar_proximo(self, segundos: int):
        def executar():
            try:
                realizar_backup()
                # Tkinter não é thread-safe: agenda a atualização na thread principal
                self.after(0, self._renderizar_lista)
            except Exception:
                pass
            finally:
                if self._var_auto.get():
                    self._agendar_proximo(segundos)

        self._auto_thread = threading.Timer(segundos, executar)
        self._auto_thread.daemon = True
        self._auto_thread.start()

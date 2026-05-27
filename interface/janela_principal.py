"""
interface/janela_principal.py
--------------------------------
Janela raiz do aplicativo.
Gerencia a sidebar, troca de telas e ações globais.
"""

import customtkinter as ctk
from interface.estilos.tema import CORES, FONTES, ICONES, SIDEBAR_LARGURA, HEADER_ALTURA, PADDING_PADRAO
from interface.componentes.sidebar import Sidebar

# Importação das telas
from interface.telas.dashboard       import TelaDashboard
from interface.telas.lista_receitas  import TelaListaReceitas
from interface.telas.form_receita    import FormReceita
from interface.telas.detalhe_receita import DetalheReceita
from interface.telas.categorias      import TelaCategorias
from interface.telas.backup          import TelaBackup


class JanelaPrincipal(ctk.CTk):
    """
    Janela raiz do Chef & Receitas.
    Layout: Sidebar fixa à esquerda + área de conteúdo à direita.
    """

    def __init__(self):
        super().__init__()

        # ── Configurações da janela ──────────────────────────────────────────
        self.title("Chef & Receitas  🍽️")
        self.geometry("1200x750")
        self.minsize(900, 600)
        self.configure(fg_color=CORES["bg_janela"])

        # Tema global do CustomTkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        # Ícone da janela (opcional – não quebra se não existir)
        try:
            self.iconbitmap("assets/logo/logo.ico")
        except Exception:
            pass

        self._tela_ativa = None
        self._telas: dict = {}

        self._construir_layout()
        self._navegar("dashboard")

    # ── Layout ────────────────────────────────────────────────────────────────

    def _construir_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self._sidebar = Sidebar(self, ao_navegar_cb=self._navegar)
        self._sidebar.grid(row=0, column=0, sticky="nsew")

        # Container de conteúdo
        self._container = ctk.CTkFrame(self, fg_color=CORES["bg_janela"], corner_radius=0)
        self._container.grid(row=0, column=1, sticky="nsew")
        self._container.grid_columnconfigure(0, weight=1)
        self._container.grid_rowconfigure(0, weight=1)

        # Pré-cria as telas
        self._telas["dashboard"]  = TelaDashboard(self._container)
        self._telas["receitas"]   = TelaListaReceitas(
            self._container,
            abrir_detalhe_cb = self._abrir_detalhe,
            abrir_form_cb    = self._abrir_form,
        )
        self._telas["favoritas"]  = TelaListaReceitas(
            self._container,
            abrir_detalhe_cb = self._abrir_detalhe,
            abrir_form_cb    = self._abrir_form,
        )
        self._telas["categorias"] = TelaCategorias(self._container)
        self._telas["backup"]     = TelaBackup(self._container)

        # Posiciona todas no mesmo lugar (grid)
        for tela in self._telas.values():
            tela.grid(row=0, column=0, sticky="nsew")

    # ── Navegação ─────────────────────────────────────────────────────────────

    def _navegar(self, chave: str):
        """Exibe a tela correspondente à chave e atualiza a sidebar."""
        tela = self._telas.get(chave)
        if tela is None:
            return

        if chave == "favoritas":
            tela._var_fav.set(True)

        tela.tkraise()
        tela.atualizar()
        self._tela_ativa = chave
        self._sidebar.marcar_ativo(chave)

    # ── Janelas flutuantes ────────────────────────────────────────────────────

    def _abrir_form(self, receita_id=None):
        """Abre o formulário de criação/edição em janela Toplevel."""
        FormReceita(
            self,
            receita_id  = receita_id,
            ao_salvar_cb = self._apos_salvar,
        )

    def _abrir_detalhe(self, receita_id: int):
        """Abre a tela de detalhes em janela Toplevel."""
        DetalheReceita(
            self,
            receita_id   = receita_id,
            ao_editar_cb = self._abrir_form,
            ao_excluir_cb= self._apos_salvar,
        )

    def _apos_salvar(self):
        """Callback executado após criar/editar/excluir receita."""
        tela = self._telas.get(self._tela_ativa)
        if tela and hasattr(tela, "atualizar"):
            tela.atualizar()
        # Sempre atualiza o dashboard para refletir contadores corretos
        self._telas["dashboard"].atualizar()

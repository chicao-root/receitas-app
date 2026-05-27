"""
interface/telas/exportar.py
-----------------------------
Exportação de receitas para PDF usando ReportLab.
Também contém a função de impressão (abre o PDF gerado).
"""

import os
import sys
import platform
import subprocess
from pathlib import Path
from datetime import datetime
from tkinter import messagebox, filedialog

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, HRFlowable,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER

import banco.receitas as dao_rec

# Pasta de saída de PDFs
BASE_DIR = Path(__file__).resolve().parent.parent.parent
PDF_DIR  = BASE_DIR / "pdfs"
PDF_DIR.mkdir(exist_ok=True)

# ─── Paleta ────────────────────────────────────────────────────────────────
COR_ACENTO   = colors.HexColor("#E8A427")
COR_ESCURO   = colors.HexColor("#1C2128")
COR_CINZA    = colors.HexColor("#8B949E")
COR_TEXTO    = colors.HexColor("#E6EDF3")
COR_BRANCO   = colors.white


def exportar_pdf(receita_id: int, destino: str = None) -> str:
    """
    Gera o PDF de uma receita e salva em `destino`.
    Se destino=None, abre uma caixa de diálogo para escolha.
    Retorna o caminho do arquivo gerado.
    """
    rec = dao_rec.buscar_receita_por_id(receita_id)
    if not rec:
        raise ValueError(f"Receita {receita_id} não encontrada.")

    if not destino:
        nome_sugerido = _nome_seguro(rec["nome"]) + ".pdf"
        destino = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=nome_sugerido,
            initialdir=str(PDF_DIR),
            filetypes=[("PDF", "*.pdf")],
            title="Salvar PDF da Receita",
        )
        if not destino:
            return ""   # usuário cancelou

    _gerar_pdf(rec, destino)
    messagebox.showinfo("PDF gerado", f"✅ PDF salvo em:\n{destino}")
    return destino


def imprimir_receita(receita_id: int):
    """Gera PDF temporário e abre com o visualizador padrão do sistema."""
    rec = dao_rec.buscar_receita_por_id(receita_id)
    if not rec:
        messagebox.showerror("Erro", "Receita não encontrada.")
        return

    caminho = str(PDF_DIR / f"_print_{receita_id}.pdf")
    _gerar_pdf(rec, caminho)

    sistema = platform.system()
    try:
        if sistema == "Windows":
            os.startfile(caminho)
        elif sistema == "Darwin":
            subprocess.run(["open", caminho])
        else:
            subprocess.run(["xdg-open", caminho])
    except Exception as e:
        messagebox.showerror("Erro ao abrir PDF", str(e))


# ════════════════════════════════════════════════════════════════════════════
#  Geração do documento
# ════════════════════════════════════════════════════════════════════════════

def _gerar_pdf(rec: dict, caminho: str):
    doc = SimpleDocTemplate(
        caminho,
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
        title=rec["nome"],
        author="Chef & Receitas",
    )

    estilos = _estilos()
    story   = []

    # ── Cabeçalho colorido ────────────────────────────────────────────────────
    cor_cat = rec.get("categoria_cor") or "#E8A427"
    cor_hex = colors.HexColor(cor_cat)

    dados_header = [[
        Paragraph(f"<b>{rec['nome']}</b>", estilos["titulo_rec"]),
        Paragraph(rec.get("categoria_nome") or "Sem categoria", estilos["cat"]),
    ]]
    tbl_header = Table(dados_header, colWidths=["70%", "30%"])
    tbl_header.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), cor_hex),
        ("TEXTCOLOR",   (0,0), (-1,-1), colors.black),
        ("ALIGN",       (1,0), (1,0), "RIGHT"),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",  (0,0), (-1,-1), 12),
        ("BOTTOMPADDING",(0,0),(-1,-1), 12),
        ("LEFTPADDING", (0,0), (-1,-1), 12),
        ("RIGHTPADDING",(0,0), (-1,-1), 12),
        ("ROUNDEDCORNERS", (0,0), (-1,-1), [8, 8, 8, 8]),
    ]))
    story.append(tbl_header)
    story.append(Spacer(1, 0.4*cm))

    # ── Meta informações ─────────────────────────────────────────────────────
    fav = "⭐ Favorita" if rec.get("favorita") else ""
    meta_items = []
    if rec.get("tempo_preparo"):
        meta_items.append(f"⏱ Tempo: {rec['tempo_preparo']} min")
    if rec.get("rendimento"):
        meta_items.append(f"🍴 Rendimento: {rec['rendimento']}")
    if fav:
        meta_items.append(fav)
    data_str = (rec.get("criada_em") or "")[:10]
    if data_str:
        meta_items.append(f"📅 Cadastrada: {data_str}")

    if meta_items:
        story.append(Paragraph("  |  ".join(meta_items), estilos["meta"]))
        story.append(Spacer(1, 0.3*cm))

    story.append(HRFlowable(width="100%", thickness=1, color=COR_CINZA))
    story.append(Spacer(1, 0.4*cm))

    # ── Ingredientes ─────────────────────────────────────────────────────────
    story.append(Paragraph("🧂  Ingredientes", estilos["secao"]))
    story.append(Spacer(1, 0.2*cm))
    for linha in (rec.get("ingredientes") or "").split("\n"):
        linha = linha.strip()
        if linha:
            story.append(Paragraph(f"• {linha}", estilos["item"]))
    story.append(Spacer(1, 0.4*cm))

    # ── Modo de preparo ──────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=COR_CINZA))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph("👨‍🍳  Modo de Preparo", estilos["secao"]))
    story.append(Spacer(1, 0.2*cm))

    for i, passo in enumerate((rec.get("modo_preparo") or "").split("\n"), 1):
        passo = passo.strip()
        if passo:
            story.append(Paragraph(f"{i}. {passo}", estilos["passo"]))
            story.append(Spacer(1, 0.1*cm))

    # ── Observações ──────────────────────────────────────────────────────────
    if rec.get("observacoes"):
        story.append(Spacer(1, 0.4*cm))
        story.append(HRFlowable(width="100%", thickness=1, color=COR_CINZA))
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("💡  Observações", estilos["secao"]))
        story.append(Spacer(1, 0.2*cm))
        story.append(Paragraph(rec["observacoes"], estilos["item"]))

    # ── Rodapé ───────────────────────────────────────────────────────────────
    story.append(Spacer(1, 1*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=COR_CINZA))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(
        f"Gerado por Chef & Receitas  ·  {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        estilos["rodape"],
    ))

    doc.build(story)


def _estilos() -> dict:
    estilos_base = getSampleStyleSheet()
    return {
        "titulo_rec": ParagraphStyle("titulo_rec",
            fontName="Helvetica-Bold", fontSize=18, textColor=colors.black),
        "cat": ParagraphStyle("cat",
            fontName="Helvetica", fontSize=11, textColor=colors.black, alignment=TA_CENTER),
        "meta": ParagraphStyle("meta",
            fontName="Helvetica", fontSize=10, textColor=COR_CINZA),
        "secao": ParagraphStyle("secao",
            fontName="Helvetica-Bold", fontSize=13, textColor=COR_ACENTO),
        "item": ParagraphStyle("item",
            fontName="Helvetica", fontSize=11, textColor=colors.black, leading=16),
        "passo": ParagraphStyle("passo",
            fontName="Helvetica", fontSize=11, textColor=colors.black, leading=16, leftIndent=10),
        "rodape": ParagraphStyle("rodape",
            fontName="Helvetica", fontSize=8, textColor=COR_CINZA, alignment=TA_CENTER),
    }


def _nome_seguro(nome: str) -> str:
    """Remove caracteres inválidos para nome de arquivo."""
    chars_invalidos = r'\/:*?"<>|'
    for c in chars_invalidos:
        nome = nome.replace(c, "_")
    return nome[:60]

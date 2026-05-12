import pdfplumber
import re
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

from app.utils.pdf_utils import NumeracaoCanvas, criar_desenhar_cabecalho

def extrair_grupo_codigo(linha):
    try:
        descricao = str(linha[0])
        match = re.search(r'Cod\.:\s*([A-Za-z0-9]+)', descricao)
        if not match:
            return 0
        codigo = match.group(1)
        if "B" in codigo:
            return int(codigo[0])
        return int(codigo[-1])
    except:
        return 0

def obter_celula_segura(linha, indice):
    return linha[indice] if indice < len(linha) else ''

def extrair_cabecalho_limpo(pdf_path):
    cliente = "Não identificado"
    projeto = "Não identificado"
    data_hora = "Não identificada"

    with pdfplumber.open(pdf_path) as pdf:
        texto = pdf.pages[0].extract_text() or ""
        texto_limpo = re.sub(r'\s+', ' ', texto)

        match_cliente = re.search(r'Cliente:\s*(.*?)(?=Projeto:)', texto_limpo, re.IGNORECASE)
        if match_cliente:
            cliente = match_cliente.group(1).strip()

        match_data = re.search(r'Data/Hora:\s*(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2})', texto_limpo, re.IGNORECASE)
        if match_data:
            data_hora = match_data.group(1).strip()

        match_projeto = re.search(r'Projeto:\s*(.*?)(?=Chapas\b|Sobras\b|Descrição\b|$)', texto_limpo, re.IGNORECASE)
        if match_projeto:
            projeto_bruto = match_projeto.group(1)
            projeto_limpo = re.sub(r'Data/Hora:\s*\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}', '', projeto_bruto, flags=re.IGNORECASE)
            projeto = re.sub(r'\s+', ' ', projeto_limpo).strip().rstrip('- ')

    return cliente, projeto, data_hora

def organizar_pdf_sobras(caminho_entrada, caminho_saida):
    cabecalho_mestre = None
    dados_mestre = []
    indices_desejados = [0, 1, 2, 3, 6, 7, 8]

    cliente, projeto, data_hora = extrair_cabecalho_limpo(caminho_entrada)

    with pdfplumber.open(caminho_entrada) as pdf:
        for pagina in pdf.pages:
            tabelas = pagina.extract_tables()
            for tabela in tabelas:
                tabela_limpa = []
                for linha in tabela:
                    linha_limpa = [str(c).replace('\n', ' ').strip() if c else '' for c in linha]
                    if any(linha_limpa):
                        tabela_limpa.append(linha_limpa)

                if not tabela_limpa:
                    continue

                cabecalho_tabela_str = str(tabela_limpa[0]).lower()
                if 'descrição' in cabecalho_tabela_str:
                    if cabecalho_mestre is None:
                        cabecalho_mestre = [obter_celula_segura(tabela_limpa[0], i) for i in indices_desejados]

                    for linha in tabela_limpa[1:]:
                        dados_mestre.append([obter_celula_segura(linha, i) for i in indices_desejados])

    chapas_inteiras = []
    outras_sobras = []

    for item in dados_mestre:
        medidas = [str(item[1]).strip(), str(item[2]).strip(), str(item[3]).strip()]
        if any("244" in m for m in medidas) and any("122" in m for m in medidas):
            chapas_inteiras.append(item)
        else:
            outras_sobras.append(item)

    outras_sobras_organizadas = sorted(outras_sobras, key=extrair_grupo_codigo)
    chapas_inteiras_organizadas = sorted(chapas_inteiras, key=extrair_grupo_codigo)
    dados_organizados = chapas_inteiras_organizadas + outras_sobras_organizadas

    largura_pagina, _ = A4
    margem_esq = 30
    margem_dir = 30
    largura_util = largura_pagina - margem_esq - margem_dir
    larguras_secundarias = [50, 50, 60, 40, 40, 40]
    largura_descricao = largura_util - sum(larguras_secundarias)
    larguras_colunas = [largura_descricao] + larguras_secundarias

    doc = SimpleDocTemplate(caminho_saida, pagesize=A4, rightMargin=margem_dir, leftMargin=margem_esq, topMargin=95, bottomMargin=40)
    elementos = []
    estilo_descricao = ParagraphStyle(name='Descricao', fontName='Helvetica', fontSize=8, alignment=TA_LEFT)
    tabela_final = [cabecalho_mestre]

    for linha in dados_organizados:
        texto = re.sub(r'(Cod\.:\s*)([A-Za-z0-9]+)', r'\1<b><font size="12">\2</font></b>', linha[0])
        linha[0] = Paragraph(texto, estilo_descricao)
        tabela_final.append(linha)

    tabela_pdf = Table(tabela_final, colWidths=larguras_colunas, repeatRows=1)
    tabela_pdf.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
    ]))
    elementos.append(tabela_pdf)

    rotina_cabecalho = criar_desenhar_cabecalho(cliente, projeto, data_hora)
    doc.build(elementos, onFirstPage=rotina_cabecalho, onLaterPages=rotina_cabecalho, canvasmaker=NumeracaoCanvas)
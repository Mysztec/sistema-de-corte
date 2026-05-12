import re

def ler_arquivo_seguro(caminho):
    codificacoes = ['utf-16', 'utf-8-sig', 'cp1252', 'iso-8859-1']
    for cod in codificacoes:
        try:
            with open(caminho, 'r', encoding=cod) as f:
                conteudo = f.read()
                if '\x00' not in conteudo:
                    return conteudo
        except Exception:
            continue
    
    with open(caminho, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def organizar_csv_app(caminho_entrada, caminho_saida):
    linhas_processadas = []
    conteudo = ler_arquivo_seguro(caminho_entrada)
    
    if not conteudo or not conteudo.strip():
        return

    linhas = conteudo.strip().split('\n')
    primeira_linha = linhas[0]
    contagens = {'\t': primeira_linha.count('\t'), ';': primeira_linha.count(';'), ',': primeira_linha.count(',')}
    separador = max(contagens, key=contagens.get)
    if contagens[separador] == 0:
        separador = ';'
    
    for linha in linhas:
        linha = linha.strip()
        if not linha:
            continue
            
        colunas = linha.split(separador)
        
        if len(colunas) >= 4:
            nomenclatura_original = colunas[0].strip()
            nomenclatura_limpa = re.sub(r'[^A-Za-z0-9]', '', nomenclatura_original).upper()
            
            if 'NOMENCLATURA' in nomenclatura_limpa or nomenclatura_limpa == 'T' or not nomenclatura_limpa:
                continue
                
            nomenclatura_final = nomenclatura_original.strip('"').strip("'")
            quantidade = re.sub(r'[^0-9]', '', colunas[1])
            if not quantidade:
                continue

            largura = re.sub(r'[^0-9,]', '', colunas[2].replace('.', ','))
            altura = re.sub(r'[^0-9,]', '', colunas[3].replace('.', ','))
            
            if ',' in largura:
                partes = largura.split(',')
                decimal = partes[1].rstrip('0')
                largura = f"{partes[0]},{decimal}" if decimal else partes[0]
            if not largura: largura = "0"

            if ',' in altura:
                partes = altura.split(',')
                decimal = partes[1].rstrip('0')
                altura = f"{partes[0]},{decimal}" if decimal else partes[0]
            if not altura: altura = "0"
            
            novo_valor = "1,8" 
            linha_texto = f"{nomenclatura_final};{quantidade};{largura};{altura};{novo_valor}"
            linhas_processadas.append(linha_texto)
    
    with open(caminho_saida, 'w', encoding='cp1252', errors='replace') as f:
        for l in linhas_processadas:
            f.write(l + "\n")
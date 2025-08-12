import fitz  # PyMuPDF
import pandas as pd
import re
import unicodedata

# Função para normalizar nomes
def normalizar(texto):
    return unicodedata.normalize("NFKD", texto.upper()).encode("ASCII", "ignore").decode("utf-8")

# 1. Extrair dados dos prefeitos (bloco de 6 linhas)
def extrair_prefeitos(path_pdf):
    with fitz.open(path_pdf) as pdf:
        texto = "\n".join([pagina.get_text() for pagina in pdf])

    linhas = [linha.strip() for linha in texto.split("\n") if linha.strip()]
    dados = []

    i = 0
    while i < len(linhas) - 5:
        if re.match(r'^\d{3}$', linhas[i]):  # ex: 001
            municipio = normalizar(linhas[i+1])
            prefeito = linhas[i+2]
            contato = linhas[i+3]
            modo = linhas[i+4]
            partido = linhas[i+5]
            dados.append([municipio, prefeito, contato, modo, partido])
            i += 6
        else:
            i += 1

    print(f"🧾 Prefeitos extraídos: {len(dados)}")
    return pd.DataFrame(dados, columns=["Municipio", "Prefeito", "Contato", "Modo", "Partido"])

# 2. Extrair códigos
def extrair_codigos(path_pdf):
    with fitz.open(path_pdf) as pdf:
        texto = "\n".join([pagina.get_text() for pagina in pdf])

    linhas = [linha.strip() for linha in texto.split("\n") if linha.strip()]
    dados = []

    i = 0
    while i < len(linhas) - 2:
        if re.match(r"^\d{7}$", linhas[i]) and linhas[i+2] == "1":
            codigo = linhas[i]
            municipio = normalizar(linhas[i+1])
            dados.append([codigo, municipio])
            i += 3
        else:
            i += 1

    print(f"🏷️ Códigos extraídos: {len(dados)}")
    return pd.DataFrame(dados, columns=["Codigo", "Municipio"])

# 3. Unificar e salvar
def unificar_e_salvar(pdf_prefeitos, pdf_codigos, caminho_saida):
    df_prefeitos = extrair_prefeitos(pdf_prefeitos)
    df_codigos = extrair_codigos(pdf_codigos)

    df_prefeitos["Municipio"] = df_prefeitos["Municipio"].apply(normalizar)
    df_codigos["Municipio"] = df_codigos["Municipio"].apply(normalizar)

    # Faz merge incluindo todos os municípios
    df_final = pd.merge(df_codigos, df_prefeitos, on="Municipio", how="outer")

    # Coloca numeração
    df_final.insert(0, "Nº", range(1, len(df_final) + 1))

    # Ordena, mas mantém vazios no final
    df_final = df_final.sort_values(by=["Codigo", "Municipio"], na_position="last")

    # Salva
    df_final.to_excel(caminho_saida, index=False)

    print(f"✅ Planilha salva em: {caminho_saida}")
    print(f"📌 Total de municípios: {len(df_final)}")
    print(f"📌 Municípios com código: {df_final['Codigo'].notnull().sum()}")
    print(f"📌 Municípios com dados de prefeito: {df_final['Prefeito'].notnull().sum()} de {len(df_final)}")

# 4. Execução principal
if __name__ == "__main__":
    # ⚙️ Caminhos dos arquivos
    pdf1 = "/Users/luizhsena/Downloads/prefeitos.pdf"
    pdf2 = "/Users/luizhsena/Downloads/codigos.pdf"
    Saida = "/Users/luizhsena/Downloads/prefeitos_com_codigos.xlsx"

    unificar_e_salvar(pdf1, pdf2, Saida)
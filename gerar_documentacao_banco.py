from pathlib import Path
from datetime import datetime
from db_utils import ler_env, extrair_tabelas_json, gerar_consultas, executar_consultas


# =========================================================
# 1) HTML NO FORMATO ORIGINAL (COM TODOS OS ESTILOS)
# =========================================================
def gerar_html(resultados, titulo, arquivo_saida):

    data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")

    html = [
        "<!DOCTYPE html>",
        "<html lang='pt-BR'>",
        "<head>",
        "    <meta charset='UTF-8'>",
        f"    <title>{titulo}</title>",
        "    <style>",
        "        body { font-family: Arial, sans-serif; margin: 20px; }",
        "        h1, h2, h3 { color: #2c3e50; }",
        "        table { border-collapse: collapse; width: 100%; margin-bottom: 20px; }",
        "        th, td { border: 1px solid #ccc; padding: 6px 10px; text-align: left; }",
        "        th { background-color: #f5f5f5; }",
        "        .section { margin-bottom: 40px; }",
        "        .timestamp { font-size: 0.85em; color: #555; margin-top: -10px; margin-bottom: 20px; }",
        "    </style>",
        "</head>",
        "<body>",
        f"    <h1>{titulo}</h1>",
        f"    <p class='timestamp'>Gerado automaticamente em {data_geracao}</p>"
    ]

    # -----------------------------------------
    # 1) TABELAS E COLUNAS
    # -----------------------------------------
    html.append("<div class='section'><h2>1. Tabelas e Colunas</h2>")
    df = resultados.get("tabelas_colunas")

    if df is not None and not df.empty:
        for tabela in df["table_name"].unique():
            subtabela = df[df["table_name"] == tabela]
            html.append(f"<h3>Tabela: {tabela}</h3>")
            html.append(
                subtabela[
                    [
                        "column_name",
                        "data_type",
                        "character_maximum_length",
                        "is_nullable",
                        "column_default",
                    ]
                ].to_html(index=False, escape=False, border=0)
            )
    html.append("</div>")

    # -----------------------------------------
    # 2) CHAVES PRIMÁRIAS
    # -----------------------------------------
    html.append("<div class='section'><h2>2. Chaves Primárias</h2>")
    df = resultados.get("chaves_primarias")
    if df is not None and not df.empty:
        html.append(df.to_html(index=False, escape=False, border=0))
    html.append("</div>")

    # -----------------------------------------
    # 3) CHAVES ESTRANGEIRAS
    # -----------------------------------------
    html.append("<div class='section'><h2>3. Chaves Estrangeiras</h2>")
    df = resultados.get("chaves_estrangeiras")
    if df is not None and not df.empty:
        html.append(df.to_html(index=False, escape=False, border=0))
    html.append("</div>")

    # -----------------------------------------
    # 4) ÍNDICES
    # -----------------------------------------
    html.append("<div class='section'><h2>4. Índices</h2>")
    df = resultados.get("indices")
    if df is not None and not df.empty:
        html.append(df.to_html(index=False, escape=False, border=0))
    html.append("</div>")

    html.append("</body></html>")

    Path(arquivo_saida).write_text("\n".join(html), encoding="utf-8")
    print(f"💾 Documentação gerada: {arquivo_saida}")


# =========================================================
# 2) PERGUNTA O TÍTULO AUTOMATICAMENTE
# =========================================================
def definir_titulo(nome_json):
    base = nome_json.replace("package_", "").replace(".json", "")
    legivel = base.replace("_", " ").title()
    sugestao = f"Documentação do Banco de Dados – {legivel}"

    print(f"\nArquivo encontrado: {nome_json}")
    print(f"Usar título sugerido? {sugestao}")
    print("1 - Sim")
    print("2 - Digitar outro")

    op = input("Escolha [1]: ").strip()

    if op == "2":
        novo = input("Digite o título desejado: ").strip()
        return novo if novo else sugestao

    return sugestao


# =========================================================
# 3) PROCESSA CADA JSON INDIVIDUALMENTE
# =========================================================
def processar_json(arq, db_config, schema):

    print(f"\n📄 Processando: {arq.name}")

    tabelas = extrair_tabelas_json(arq)
    if not tabelas:
        print("⚠️ Nenhuma tabela encontrada nesse pacote. Pulando.")
        return

    print("🔍 Tabelas detectadas:", tabelas)

    titulo = definir_titulo(arq.name)
    saida = f"documentacao_{arq.stem.replace('package_', '')}.html"

    consultas = gerar_consultas(schema, tabelas)
    resultados = executar_consultas(db_config, consultas, schema)

    gerar_html(resultados, titulo, saida)


# =========================================================
# 4) EXECUÇÃO PRINCIPAL
# =========================================================
if __name__ == "__main__":

    db_config, schema, pasta = ler_env()

    # aceitando qualquer json que comece com "package_"
    arquivos = sorted(pasta.glob("package_*.json"))

    if not arquivos:
        print("⚠️ Nenhum package_*.json encontrado na pasta.")
        print("Pasta atual:", pasta)
        exit()

    for arq in arquivos:
        processar_json(arq, db_config, schema)

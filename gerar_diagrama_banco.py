from pathlib import Path
from db_utils import ler_env, extrair_tabelas_json, buscar_colunas_e_fks


def gerar_plantuml(colunas, fks, saida):
    linhas = ["@startuml", "hide circle", "skinparam classAttributeIconSize 0"]

    tabelas = {}
    for t, col, tipo in colunas:
        tabelas.setdefault(t, []).append((col, tipo))

    for t, cols in tabelas.items():
        linhas.append(f"class {t} {{")
        for c, tp in cols:
            linhas.append(f"  {tp} {c}")
        linhas.append("}")

    for a, col_fk, b, col_ref in fks:
        linhas.append(f"{a} --> {b} : {col_fk}")

    linhas.append("@enduml")

    Path(saida).write_text("\n".join(linhas), encoding="utf-8")
    print("Gerado:", saida)


def processar_json(arq, db_config, schema):
    tabelas = extrair_tabelas_json(arq)
    if not tabelas:
        print("Sem tabelas:", arq)
        return

    colunas, fks = buscar_colunas_e_fks(db_config, schema, tabelas)

    slug = arq.stem.replace("package_", "")
    saida = f"diagrama_classe_{slug}.puml"

    gerar_plantuml(colunas, fks, saida)


if __name__ == "__main__":
    db_config, schema, pasta = ler_env()

    arquivos = sorted(pasta.glob("package_*.json"))

    if not arquivos:
        print("Nenhum package_*.json encontrado.")
        exit()

    for arq in arquivos:
        processar_json(arq, db_config, schema)

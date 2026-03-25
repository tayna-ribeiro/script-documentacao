# ============================
# db_utils.py
# ============================
import json
import psycopg2
from psycopg2 import sql
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
import os


# -------------------------------------
# Carregar variáveis do .env
# -------------------------------------
def ler_env():
    load_dotenv()

    db_config = {
        "host": os.getenv("DB_HOST"),
        "port": os.getenv("DB_PORT"),
        "dbname": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
    }

    schema = os.getenv("DB_SCHEMA", "public")
    pasta_packs = Path(os.getenv("PACKS_PATH", "."))

    return db_config, schema, pasta_packs


# -------------------------------------
# JSON → tabelas
# -------------------------------------
def extrair_tabelas_json(caminho_json: Path):
    with caminho_json.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if "dataObjects" in data:
        objs = data["dataObjects"]
    elif "businessObjects" in data:
        objs = data["businessObjects"]
    else:
        objs = []

    return [obj["name"] for obj in objs if obj.get("name")]


# -------------------------------------
# Consultas SQL
# -------------------------------------
def gerar_consultas(schema, tabelas):
    if not tabelas:
        raise ValueError("Nenhuma tabela para gerar consultas.")

    schema_lit = sql.Literal(schema)
    tabelas_lit = sql.SQL(", ").join(sql.Literal(t) for t in tabelas)

    return {
        "tabelas_colunas": sql.SQL("""
            SELECT table_name, column_name, data_type,
                   character_maximum_length, is_nullable, column_default
            FROM information_schema.columns
            WHERE table_schema = {schema}
              AND table_name IN ({tabelas})
            ORDER BY table_name, ordinal_position;
        """).format(schema=schema_lit, tabelas=tabelas_lit),

        "chaves_primarias": sql.SQL("""
            SELECT tc.table_name, kcu.column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
              ON tc.constraint_name = kcu.constraint_name
            WHERE tc.constraint_type = 'PRIMARY KEY'
              AND tc.table_schema = {schema}
              AND tc.table_name IN ({tabelas})
            ORDER BY tc.table_name;
        """).format(schema=schema_lit, tabelas=tabelas_lit),

        "chaves_estrangeiras": sql.SQL("""
            SELECT
                kcu.table_name,
                kcu.column_name,
                ccu.table_name AS foreign_table_name,
                ccu.column_name AS foreign_column_name
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
              ON tc.constraint_name = kcu.constraint_name
            JOIN information_schema.referential_constraints AS rc
              ON rc.constraint_name = tc.constraint_name
            JOIN information_schema.constraint_column_usage AS ccu
              ON ccu.constraint_name = rc.unique_constraint_name
            WHERE tc.constraint_type = 'FOREIGN KEY'
              AND kcu.table_schema = {schema}
              AND kcu.table_name IN ({tabelas})
            ORDER BY kcu.table_name, kcu.column_name;
        """).format(schema=schema_lit, tabelas=tabelas_lit),

        "indices": sql.SQL("""
            SELECT t.relname AS table_name, i.relname AS index_name,
                   a.attname AS column_name,
                   ix.indisunique AS is_unique, ix.indisprimary AS is_primary
            FROM pg_class t, pg_class i, pg_index ix,
                 pg_attribute a, pg_namespace n
            WHERE t.oid = ix.indrelid
              AND i.oid = ix.indexrelid
              AND a.attrelid = t.oid
              AND a.attnum = ANY(ix.indkey)
              AND n.oid = t.relnamespace
              AND n.nspname = {schema}
              AND t.relname IN ({tabelas})
            ORDER BY t.relname, i.relname;
        """).format(schema=schema_lit, tabelas=tabelas_lit)
    }


# -------------------------------------
# Rodar SQL
# -------------------------------------
def executar_consultas(db_config, queries, schema_default):
    conn = psycopg2.connect(**db_config)

    with conn.cursor() as cur:
        cur.execute(sql.SQL("SET search_path TO {};").format(sql.Identifier(schema_default)))

    resultados = {}

    try:
        for nome, query_obj in queries.items():
            query_str = query_obj.as_string(conn)
            resultados[nome] = pd.read_sql_query(query_str, conn)
    finally:
        conn.close()

    return resultados


# -------------------------------------
# Colunas + FKs para diagramas
# -------------------------------------
def buscar_colunas_e_fks(db_config, schema, tabelas):
    conn = psycopg2.connect(**db_config)
    cur = conn.cursor()

    schema_lit = sql.Literal(schema)
    tabelas_lit = sql.SQL(", ").join(sql.Literal(x) for x in tabelas)

    query_colunas = sql.SQL("""
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = {schema} AND table_name IN ({tabelas})
        ORDER BY table_name, ordinal_position;
    """).format(schema=schema_lit, tabelas=tabelas_lit)
    
    cur.execute(query_colunas)
    colunas = cur.fetchall()

    query_fks = sql.SQL("""
        SELECT 
            tc.table_name,
            kcu.column_name,
            ccu.table_name,
            ccu.column_name
        FROM information_schema.table_constraints AS tc
        JOIN information_schema.key_column_usage AS kcu
          ON tc.constraint_name = kcu.constraint_name
        JOIN information_schema.constraint_column_usage AS ccu
          ON ccu.constraint_name = tc.constraint_name
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = {schema}
          AND tc.table_name IN ({tabelas});
    """).format(schema=schema_lit, tabelas=tabelas_lit)
    
    cur.execute(query_fks)
    fks = cur.fetchall()

    cur.close()
    conn.close()

    return colunas, fks

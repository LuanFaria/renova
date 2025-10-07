import geopandas as gpd
import pandas as pd
import psycopg2
from psycopg2 import sql
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, simpledialog

# === CONFIGURAÇÃO DO BANCO ===
db_config = {
    "dbname": "postgis_34_sample",
    "user": "postgres",
    "password": "postgres",
    "host": "localhost",
    "port": "5432"
}

# === FUNÇÃO PRINCIPAL ===
def processar_shapefile(caminho_shp, analista, usina, db_config):
    # Ler shapefile
    gdf = gpd.read_file(caminho_shp)
    gdf["longitude"] = gdf.geometry.x
    gdf["latitude"] = gdf.geometry.y
    gdf["analista"] = analista
    gdf["usina"] = usina
    gdf["data_atualizacao"] = datetime.now()

    # Exportar Excel (registro)
    caminho_excel = caminho_shp.replace(".shp", "_exportado.xlsx")
    gdf.drop(columns="geometry").to_excel(caminho_excel, index=False)
    print(f"✅ Excel gerado: {caminho_excel}")

    # Inserir ou atualizar no banco
    upsert_no_banco(gdf, db_config)

    # Atualizar cod_imovel automaticamente (apenas CARs válidos)
    atualizar_cod_imovel(db_config)
    print("✅ Processo concluído com sucesso!")


# === INSERÇÃO / ATUALIZAÇÃO NO BANCO ===
def upsert_no_banco(gdf, db_config):
    conn = psycopg2.connect(**db_config)
    cur = conn.cursor()

    for _, row in gdf.iterrows():
        insert_query = sql.SQL("""
            INSERT INTO renova.supressao 
            (analista, analista_atualizacao, usina, cod_imovel, longitude, latitude, data_atualizacao, geom)
            VALUES (%s, NULL, %s, NULL, %s, %s, %s, ST_SetSRID(ST_MakePoint(%s, %s), 4326))
            ON CONFLICT (longitude, latitude)
            DO UPDATE
                SET analista_atualizacao = EXCLUDED.analista,
                    usina = EXCLUDED.usina,
                    data_atualizacao = EXCLUDED.data_atualizacao,
                    geom = EXCLUDED.geom;
        """)
        cur.execute(insert_query, (
            row["analista"],
            row["usina"],
            row["longitude"],
            row["latitude"],
            row["data_atualizacao"],
            row["longitude"],
            row["latitude"]
        ))

    conn.commit()
    cur.close()
    conn.close()
    print("✅ Dados inseridos/atualizados no banco.")


# === ATUALIZAÇÃO DO cod_imovel (IGNORA CAR CANCELADO) ===
def atualizar_cod_imovel(db_config):
    conn = psycopg2.connect(**db_config)
    cur = conn.cursor()

    # Atualiza apenas com CARs válidos (não cancelados)
    query = """
        WITH car_validos AS (
            SELECT cod_imovel, geometry
            FROM renova.car_area_imovel
            WHERE ind_status <> 'CA' OR ind_status IS NULL
        )
        UPDATE renova.supressao AS s
        SET cod_imovel = c.cod_imovel
        FROM car_validos c
        WHERE ST_Contains(c.geometry, s.geom);
    """
    cur.execute(query)
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Coluna cod_imovel atualizada (apenas CARs válidos).")


# === INTERFACE SIMPLES ===
def interface():
    root = tk.Tk()
    root.withdraw()

    caminho_shp = filedialog.askopenfilename(
        title="Selecione o shapefile de pontos",
        filetypes=[("Shapefile", "*.shp")]
    )

    if not caminho_shp:
        print("❌ Nenhum shapefile selecionado.")
        return

    analistas = ["Luan", "Marcos", "João", "Maria"]
    analista = simpledialog.askstring("Analista", f"Informe o nome do analista ({', '.join(analistas)})")
    usina = simpledialog.askstring("Usina", "Informe o nome da usina:")

    if not analista or not usina:
        print("❌ Campos obrigatórios não preenchidos.")
        return

    processar_shapefile(caminho_shp, analista, usina, db_config)


# === EXECUÇÃO ===
if __name__ == "__main__":
    interface()

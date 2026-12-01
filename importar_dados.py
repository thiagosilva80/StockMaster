
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

BANCO_ORIGEM = BASE_DIR / "Power_bi" / "stockmaster_bi.db"
BANCO_DESTINO = BASE_DIR / "stockmaster.db"

TABELAS = [
    "tbl_categorias",
    "tbl_fornecedores",
    "tbl_produtos",
    "tbl_movimentacoes"
]


def importar_dados():

    if not BANCO_ORIGEM.exists():
        print("Banco de origem não encontrado.")
        return

    if not BANCO_DESTINO.exists():
        print("Banco principal não encontrado.")
        return

    origem = sqlite3.connect(
        BANCO_ORIGEM.as_uri() + "?mode=ro",
        uri=True
    )

    destino = sqlite3.connect(BANCO_DESTINO)
    destino.execute("PRAGMA foreign_keys = ON")

    try:
        # Criar backup antes da importação
        pasta_backup = BASE_DIR / "backups"
        pasta_backup.mkdir(exist_ok=True)

        data = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        arquivo_backup = pasta_backup / f"stockmaster_{data}.db"

        backup = sqlite3.connect(arquivo_backup)

        try:
            destino.backup(backup)
        finally:
            backup.close()

        print("Backup criado com sucesso!")

        destino.execute("BEGIN IMMEDIATE")

        # Evitar duplicações e conflitos de IDs
        for tabela in TABELAS:
            total = destino.execute(
                f"SELECT COUNT(*) FROM {tabela}"
            ).fetchone()[0]

            if total > 0:
                raise ValueError(
                    f"A tabela {tabela} já possui registros."
                )

        # Copiar os registros
        for tabela in TABELAS:

            cursor = origem.execute(
                f"SELECT * FROM {tabela}"
            )

            registros = cursor.fetchall()

            colunas = [
                coluna[0]
                for coluna in cursor.description
            ]

            nomes = ", ".join(colunas)

            parametros = ", ".join(
                ["?"] * len(colunas)
            )

            sql = f"""
                INSERT INTO {tabela} ({nomes})
                VALUES ({parametros})
            """

            destino.executemany(sql, registros)

            print(
                f"{tabela}: "
                f"{len(registros)} registros importados."
            )

        destino.commit()

        print("\nImportação concluída com sucesso!")

    except Exception as erro:

        destino.rollback()

        print("Importação cancelada:", erro)

    finally:

        origem.close()
        destino.close()


if __name__ == "__main__":
    importar_dados()

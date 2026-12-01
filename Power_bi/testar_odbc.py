
import pyodbc

try:
    conexao = pyodbc.connect(
        "DSN=StockMaster_BI;",
        timeout=10
    )

    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM tbl_produtos")
    total = cursor.fetchone()[0]

    print("Conexão ODBC realizada com sucesso!")
    print(f"Total de produtos: {total}")

    conexao.close()

except Exception as erro:
    print("Erro na conexão ODBC:")
    print(erro)


from database.conexao import criar_conexao


# Resumo geral do estoque
def resumo_estoque():

    conexao = criar_conexao()

    try:
        with conexao.cursor() as cursor:

            cursor.execute("""
                SELECT
                    COUNT(*) AS total_produtos,
                    COALESCE(SUM(quantidade_produto), 0) AS total_unidades,
                    COALESCE(SUM(
                        quantidade_produto * preco_compra_produto
                    ), 0) AS valor_estoque
                FROM tbl_produtos
            """)

            return cursor.fetchone()

    finally:
        conexao.close()


# Identificar produtos com estoque baixo
def estoque_baixo():

    conexao = criar_conexao()

    try:
        with conexao.cursor() as cursor:

            cursor.execute("""
                SELECT
                    nome_produto,
                    quantidade_produto
                FROM tbl_produtos
                WHERE quantidade_produto <= 5
                ORDER BY quantidade_produto ASC
            """)

            return cursor.fetchall()

    finally:
        conexao.close()


# Identificar produtos com mais saídas
def produtos_mais_vendidos():

    conexao = criar_conexao()

    try:
        with conexao.cursor() as cursor:

            cursor.execute("""
                SELECT
                    p.nome_produto,
                    SUM(m.quantidade_movimentacoes) AS total_saidas
                FROM tbl_movimentacoes AS m

                INNER JOIN tbl_produtos AS p
                    ON m.produtos_id = p.id_produto

                WHERE m.tipo_movimentacoes = 'Saída'

                GROUP BY p.id_produto, p.nome_produto

                ORDER BY total_saidas DESC

                LIMIT 5
            """)

            return cursor.fetchall()

    finally:
        conexao.close()


# Identificar produtos sem movimentações nos últimos 30 dias
def produtos_parados():

    conexao = criar_conexao()

    try:
        with conexao.cursor() as cursor:

            cursor.execute("""
                SELECT
                    p.nome_produto,
                    p.quantidade_produto
                FROM tbl_produtos AS p

                WHERE p.quantidade_produto > 0

                AND NOT EXISTS (
                    SELECT 1
                    FROM tbl_movimentacoes AS m
                    WHERE m.produtos_id = p.id_produto
                    AND datetime(m.data_movimentacoes)
                        >= datetime('now', '-30 days')
                )
            """)

            return cursor.fetchall()

    finally:
        conexao.close()

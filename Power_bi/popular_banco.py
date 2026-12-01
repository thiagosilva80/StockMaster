
import sqlite3
import random
from pathlib import Path
from datetime import datetime, timedelta

CAMINHO = Path(__file__).resolve().parent / "stockmaster_bi.db"

if not CAMINHO.exists():
    raise SystemExit("Banco BI não encontrado!")

random.seed(42)

categorias = [
    "Notebooks", "Periféricos", "Monitores",
    "Armazenamento", "Componentes", "Acessórios"
]

fornecedores = [
    "Tech Distribuidora", "Digital Supply",
    "Info Brasil", "Max Tecnologia",
    "Eletronic Parts", "Global Tech",
    "Prime Informática", "Connect Distribuição"
]

produtos = [
    ("Notebook Dell Inspiron", 1, 2800, 3599),
    ("Notebook Lenovo IdeaPad", 1, 2300, 2999),
    ("Notebook Acer Aspire", 1, 2500, 3299),
    ("Notebook ASUS VivoBook", 1, 2700, 3499),
    ("Notebook Samsung Book", 1, 2200, 2899),
    ("Mouse Logitech M90", 2, 35, 69),
    ("Mouse Gamer Redragon", 2, 95, 159),
    ("Teclado Mecânico Redragon", 2, 180, 299),
    ("Teclado Logitech K120", 2, 45, 89),
    ("Headset HyperX Cloud", 2, 250, 399),
    ("Webcam Logitech C920", 2, 290, 449),
    ("Mouse Sem Fio Logitech", 2, 75, 129),
    ("Monitor LG 24 Polegadas", 3, 650, 999),
    ("Monitor Samsung 27 Polegadas", 3, 850, 1299),
    ("Monitor Gamer AOC 144Hz", 3, 950, 1499),
    ("Monitor Dell Full HD", 3, 750, 1199),
    ("Monitor ASUS 165Hz", 3, 1100, 1699),
    ("SSD Kingston 480GB", 4, 160, 259),
    ("SSD Kingston 1TB", 4, 290, 449),
    ("SSD NVMe WD 500GB", 4, 210, 349),
    ("HD Seagate 1TB", 4, 220, 359),
    ("HD Externo 2TB", 4, 350, 549),
    ("Pen Drive 64GB", 4, 35, 69),
    ("Pen Drive 128GB", 4, 60, 109),
    ("Memória RAM 8GB DDR4", 5, 110, 189),
    ("Memória RAM 16GB DDR4", 5, 190, 329),
    ("Memória RAM 16GB DDR5", 5, 280, 449),
    ("Processador Ryzen 5", 5, 650, 999),
    ("Processador Intel i5", 5, 850, 1299),
    ("Placa de Vídeo RTX 4060", 5, 1800, 2499),
    ("Placa Mãe B550", 5, 550, 899),
    ("Fonte Corsair 650W", 5, 320, 529),
    ("Cabo HDMI 2 Metros", 6, 18, 39),
    ("Cabo USB-C", 6, 15, 35),
    ("Hub USB 4 Portas", 6, 45, 89),
    ("Suporte para Notebook", 6, 55, 109),
    ("Mousepad Gamer", 6, 30, 69),
    ("Adaptador Wi-Fi USB", 6, 45, 99),
    ("Carregador Universal", 6, 85, 159),
    ("Suporte para Monitor", 6, 90, 179)
]

with sqlite3.connect(CAMINHO) as conn:
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    # Impede duplicação ao executar novamente
    cursor.execute("SELECT COUNT(*) FROM tbl_produtos")
    if cursor.fetchone()[0] > 0:
        raise SystemExit(
            "O banco já possui produtos. "
            "Nenhum dado foi inserido."
        )

    # Categorias
    for nome in categorias:
        cursor.execute(
            "INSERT INTO tbl_categorias (nome_categoria) VALUES (?)",
            (nome,)
        )

    # Fornecedores
    for i, nome in enumerate(fornecedores, start=1):
        cursor.execute("""
            INSERT INTO tbl_fornecedores
            (nome_fornecedores, telefone_fornecedores,
             email_fornecedores, endereco)
            VALUES (?, ?, ?, ?)
        """, (
            nome,
            f"1190000{i:04d}",
            f"contato{i}@exemplo.com",
            "São Paulo - SP"
        ))

    # Produtos e seus saldos iniciais
    saldos = {}

    for i, (nome, categoria, compra, venda) in enumerate(
        produtos, start=1
    ):
        estoque_inicial = random.randint(20, 100)
        fornecedor = random.randint(1, 8)

        cursor.execute("""
            INSERT INTO tbl_produtos
            (codigo_produto, nome_produto, categoria_id,
             fornecedor_id, quantidade_produto,
             preco_compra_produto, preco_venda_produto,
             data_cadastro_produto)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            f"PROD{i:04d}", nome, categoria,
            fornecedor, estoque_inicial,
            compra, venda, "2026-01-01 09:00:00"
        ))

        saldos[i] = estoque_inicial

    # Movimentações cronológicas
    eventos = []

    inicio = datetime(2026, 1, 2)
    fim = datetime(2026, 11, 5)
    dias = (fim - inicio).days

    for _ in range(150):
        data = inicio + timedelta(
            days=random.randint(0, dias),
            hours=random.randint(8, 18),
            minutes=random.randint(0, 59)
        )

        eventos.append((
            data,
            random.randint(1, 40),
            random.choice(["Entrada", "Saída"])
        ))

    eventos.sort(key=lambda item: item[0])

    for data, produto_id, tipo in eventos:
        saldo = saldos[produto_id]

        if tipo == "Saída" and saldo == 0:
            tipo = "Entrada"

        if tipo == "Entrada":
            quantidade = random.randint(5, 30)
            saldo += quantidade
        else:
            quantidade = random.randint(1, min(15, saldo))
            saldo -= quantidade

        cursor.execute("""
            INSERT INTO tbl_movimentacoes
            (produtos_id, tipo_movimentacoes,
             quantidade_movimentacoes, data_movimentacoes)
            VALUES (?, ?, ?, ?)
        """, (
            produto_id,
            tipo,
            quantidade,
            data.strftime("%Y-%m-%d %H:%M:%S")
        ))

        saldos[produto_id] = saldo

    # Atualiza o estoque final de cada produto
    for produto_id, saldo in saldos.items():
        cursor.execute("""
            UPDATE tbl_produtos
            SET quantidade_produto = ?
            WHERE id_produto = ?
        """, (saldo, produto_id))

    conn.commit()

    print("Banco StockMaster BI populado com sucesso!")
    print("6 categorias cadastradas")
    print("8 fornecedores cadastrados")
    print("40 produtos cadastrados")
    print("150 movimentações cadastradas")

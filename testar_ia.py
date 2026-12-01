
from services.estoque_service import (
    resumo_estoque,
    estoque_baixo,
    produtos_mais_vendidos,
    produtos_parados
)

print("\n===== STOCKMASTER AI =====")

print("\nRESUMO DO ESTOQUE:")
print(resumo_estoque())

print("\nPRODUTOS COM ESTOQUE BAIXO:")
for produto in estoque_baixo():
    print(produto)

print("\nPRODUTOS COM MAIS SAÍDAS:")
for produto in produtos_mais_vendidos():
    print(produto)

print("\nPRODUTOS PARADOS:")
for produto in produtos_parados():
    print(produto)

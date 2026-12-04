from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import ClassVar


class TipoProduto(str, Enum):
    NORMAL = "NORMAL"
    DESTAQUE = "DESTAQUE"


@dataclass
class Produto:
    codigo: int
    preco: Decimal
    estoque: int = 0
    tipo: ClassVar[TipoProduto] = TipoProduto.NORMAL

    def register_venda(self, quantidade: int) -> None:
        """Produto normal não reage à venda"""


@dataclass
class ProdutoDestaque(Produto):
    pontuacao: int = 10
    tipo: ClassVar[TipoProduto] = TipoProduto.DESTAQUE

    def register_venda(self, quantidade: int) -> None:
        self.pontuacao += quantidade // 10


PRODUTO_CLASSES: dict[TipoProduto, type[Produto]] = {
    TipoProduto.NORMAL: Produto,
    TipoProduto.DESTAQUE: ProdutoDestaque,
}

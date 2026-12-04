from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import Enum
from typing import ClassVar


class TipoProduto(str, Enum):
    NORMAL = "NORMAL"
    DESTAQUE = "DESTAQUE"
    IMPORTADO = "IMPORTADO"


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


@dataclass
class ProdutoImportado(Produto):
    tipo: ClassVar[TipoProduto] = TipoProduto.IMPORTADO

    def apply_reajuste(self, taxa: Decimal) -> None:
        novo_preco = self.preco * (1 + taxa / 100)
        self.preco = novo_preco.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


PRODUTO_CLASSES: dict[TipoProduto, type[Produto]] = {
    TipoProduto.NORMAL: Produto,
    TipoProduto.DESTAQUE: ProdutoDestaque,
    TipoProduto.IMPORTADO: ProdutoImportado,
}

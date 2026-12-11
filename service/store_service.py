from decimal import Decimal

from service.exceptions import (
    EstoqueInsuficienteError,
    InvalidDataError,
    ProdutoAlreadyExistsError,
    ProdutoNotFoundError,
)
from service.models import PRODUTO_CLASSES, Produto, ProdutoImportado, TipoProduto
from service.repository import ProdutoRepository


class LojaService:
    def __init__(self, repository: ProdutoRepository | None = None):
        self.repository = repository or ProdutoRepository()

    def create_produto(
        self,
        codigo: int,
        preco: Decimal | int | float,
        tipo: TipoProduto | str = TipoProduto.NORMAL,
        estoque: int = 0,
    ) -> Produto:
        self._validate_codigo(codigo)
        preco = self._parse_preco(preco)
        tipo = self._parse_tipo(tipo)
        self._validate_estoque_inicial(estoque)

        if self.repository.exists(codigo):
            raise ProdutoAlreadyExistsError(codigo)

        produto = PRODUTO_CLASSES[tipo](codigo=codigo, preco=preco, estoque=estoque)
        self.repository.save(produto)
        return produto

    def get_estoque(self, codigo: int) -> int:
        return self._get_produto(codigo).estoque

    def add_estoque(self, codigo: int, quantidade: int) -> int:
        self._validate_quantidade(quantidade)
        produto = self._get_produto(codigo)
        produto.estoque += quantidade
        self.repository.save(produto)
        return produto.estoque

    def remove_estoque(self, codigo: int, quantidade: int) -> int:
        self._validate_quantidade(quantidade)
        produto = self._get_produto(codigo)
        self._ensure_estoque(produto, quantidade)
        produto.estoque -= quantidade
        self.repository.save(produto)
        return produto.estoque

    def create_venda(self, itens: list[tuple[int, int]]) -> dict:
        if not itens:
            raise InvalidDataError("A venda deve ter pelo menos um item")

        produtos = {}
        quantidades = {}
        for codigo, quantidade in itens:
            self._validate_quantidade(quantidade)
            produtos[codigo] = self._get_produto(codigo)
            quantidades[codigo] = quantidades.get(codigo, 0) + quantidade

        for codigo, quantidade in quantidades.items():
            self._ensure_estoque(produtos[codigo], quantidade)

        resultado = []
        total = Decimal("0")
        for codigo, quantidade in itens:
            produto = produtos[codigo]
            produto.estoque -= quantidade
            self.repository.save(produto)
            subtotal = produto.preco * quantidade
            total += subtotal
            resultado.append(
                {
                    "codigo": codigo,
                    "quantidade": quantidade,
                    "subtotal": subtotal,
                    "estoque": produto.estoque,
                }
            )

        for codigo, quantidade in quantidades.items():
            produtos[codigo].register_venda(quantidade)

        return {"total": total, "itens": resultado}

    def apply_reajuste(self, taxa: Decimal | int | float) -> list[ProdutoImportado]:
        taxa = self._parse_taxa(taxa)
        importados = [p for p in self.repository.get_all() if isinstance(p, ProdutoImportado)]
        for produto in importados:
            produto.apply_reajuste(taxa)
            self.repository.save(produto)
        return importados

    def _get_produto(self, codigo: int) -> Produto:
        self._validate_codigo(codigo)
        produto = self.repository.get(codigo)
        if produto is None:
            raise ProdutoNotFoundError(codigo)
        return produto

    @staticmethod
    def _ensure_estoque(produto: Produto, quantidade: int) -> None:
        if quantidade > produto.estoque:
            raise EstoqueInsuficienteError(produto.codigo)

    @staticmethod
    def _validate_codigo(codigo: int) -> None:
        if not isinstance(codigo, int) or isinstance(codigo, bool):
            raise InvalidDataError("Código deve ser um número inteiro")

    @staticmethod
    def _validate_quantidade(quantidade: int) -> None:
        if not isinstance(quantidade, int) or isinstance(quantidade, bool):
            raise InvalidDataError("Quantidade deve ser um número inteiro")
        if quantidade <= 0:
            raise InvalidDataError("Quantidade deve ser maior que zero")

    @staticmethod
    def _validate_estoque_inicial(estoque: int) -> None:
        if not isinstance(estoque, int) or isinstance(estoque, bool):
            raise InvalidDataError("Estoque inicial deve ser um número inteiro")
        if estoque < 0:
            raise InvalidDataError("Estoque inicial não pode ser negativo")

    @staticmethod
    def _parse_tipo(tipo: TipoProduto | str) -> TipoProduto:
        try:
            return TipoProduto(tipo)
        except ValueError:
            tipos = ", ".join(t.value for t in TipoProduto)
            raise InvalidDataError(f"Tipo deve ser um destes: {tipos}") from None

    @staticmethod
    def _parse_taxa(taxa: Decimal | int | float) -> Decimal:
        if not isinstance(taxa, (Decimal, int, float)) or isinstance(taxa, bool):
            raise InvalidDataError("Taxa deve ser um número")
        taxa = Decimal(str(taxa))
        if not taxa.is_finite() or taxa <= -100:
            raise InvalidDataError("Taxa deve ser maior que -100")
        return taxa

    @staticmethod
    def _parse_preco(preco: Decimal | int | float) -> Decimal:
        if not isinstance(preco, (Decimal, int, float)) or isinstance(preco, bool):
            raise InvalidDataError("Preço deve ser um número")
        preco = Decimal(str(preco))
        if not preco.is_finite() or preco < 0:
            raise InvalidDataError("Preço não pode ser negativo")
        return preco

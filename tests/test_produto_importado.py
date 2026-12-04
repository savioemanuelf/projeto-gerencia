import unittest
from decimal import Decimal

from service import InvalidDataError, LojaService
from service.models import ProdutoImportado, TipoProduto


class TestProdutoImportado(unittest.TestCase):
    def setUp(self):
        self.service = LojaService()

    def _get_preco(self, codigo):
        return self.service.repository.get(codigo).preco

    def test_create_produto_importado(self):
        produto = self.service.create_produto(1, Decimal("200.00"), "IMPORTADO")
        self.assertIsInstance(produto, ProdutoImportado)
        self.assertEqual(produto.tipo, TipoProduto.IMPORTADO)
        self.assertEqual(produto.preco, Decimal("200.00"))
        self.assertEqual(produto.estoque, 0)

    def test_reajuste_aplica_taxa_no_preco(self):
        self.service.create_produto(1, Decimal("200.00"), TipoProduto.IMPORTADO)
        importados = self.service.apply_reajuste(10.5)
        self.assertEqual(len(importados), 1)
        self.assertEqual(importados[0].preco, Decimal("221.00"))
        self.assertEqual(self._get_preco(1), Decimal("221.00"))

    def test_reajuste_altera_apenas_importados(self):
        self.service.create_produto(1, Decimal("100.00"))
        self.service.create_produto(2, Decimal("50.00"), TipoProduto.DESTAQUE)
        self.service.create_produto(3, Decimal("200.00"), TipoProduto.IMPORTADO)
        self.service.create_produto(4, Decimal("80.00"), TipoProduto.IMPORTADO)

        importados = self.service.apply_reajuste(10)
        self.assertEqual([p.codigo for p in importados], [3, 4])
        self.assertEqual(self._get_preco(1), Decimal("100.00"))
        self.assertEqual(self._get_preco(2), Decimal("50.00"))
        self.assertEqual(self._get_preco(3), Decimal("220.00"))
        self.assertEqual(self._get_preco(4), Decimal("88.00"))

    def test_reajuste_sem_importados_retorna_lista_vazia(self):
        self.service.create_produto(1, Decimal("100.00"))
        self.assertEqual(self.service.apply_reajuste(10), [])
        self.assertEqual(self._get_preco(1), Decimal("100.00"))

    def test_reajuste_rejeita_taxa_invalida(self):
        self.service.create_produto(1, Decimal("200.00"), TipoProduto.IMPORTADO)
        for taxa in ("10", None, -100):
            with self.subTest(taxa=taxa):
                with self.assertRaises(InvalidDataError):
                    self.service.apply_reajuste(taxa)
        self.assertEqual(self._get_preco(1), Decimal("200.00"))


if __name__ == "__main__":
    unittest.main()

import unittest
from decimal import Decimal

from service import InvalidDataError, LojaService, ProdutoNotFoundError
from service.models import Produto, ProdutoDestaque, TipoProduto


class TestProdutoDestaque(unittest.TestCase):
    def setUp(self):
        self.service = LojaService()

    def _create_destaque(self, codigo=1, estoque=100):
        self.service.create_produto(codigo, Decimal("10.00"), TipoProduto.DESTAQUE)
        self.service.add_estoque(codigo, estoque)

    def _get_pontuacao(self, codigo=1):
        return self.service.repository.get(codigo).pontuacao

    def test_create_produto_sem_tipo_e_normal(self):
        produto = self.service.create_produto(1, Decimal("10.00"))
        self.assertIs(type(produto), Produto)
        self.assertEqual(produto.tipo, TipoProduto.NORMAL)

    def test_create_produto_destaque_comeca_com_10_pontos(self):
        produto = self.service.create_produto(1, Decimal("10.00"), "DESTAQUE")
        self.assertIsInstance(produto, ProdutoDestaque)
        self.assertEqual(produto.tipo, TipoProduto.DESTAQUE)
        self.assertEqual(produto.pontuacao, 10)
        self.assertEqual(produto.estoque, 0)

    def test_create_produto_rejeita_tipo_invalido(self):
        with self.assertRaises(InvalidDataError):
            self.service.create_produto(1, Decimal("10.00"), "PROMOCAO")
        with self.assertRaises(ProdutoNotFoundError):
            self.service.get_estoque(1)

    def test_venda_ganha_1_ponto_a_cada_10_unidades(self):
        self._create_destaque()
        self.service.create_venda([(1, 54)])
        self.assertEqual(self._get_pontuacao(), 15)

    def test_venda_com_menos_de_10_unidades_nao_pontua(self):
        self._create_destaque()
        self.service.create_venda([(1, 9)])
        self.assertEqual(self._get_pontuacao(), 10)

    def test_venda_soma_itens_do_mesmo_produto(self):
        self._create_destaque()
        self.service.create_venda([(1, 6), (1, 6)])
        self.assertEqual(self._get_pontuacao(), 11)

    def test_saida_de_estoque_nao_pontua(self):
        self._create_destaque()
        self.service.remove_estoque(1, 30)
        self.assertEqual(self._get_pontuacao(), 10)


if __name__ == "__main__":
    unittest.main()

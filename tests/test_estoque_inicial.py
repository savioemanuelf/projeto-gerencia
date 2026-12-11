import unittest
from decimal import Decimal

from service import LojaService
from service.exceptions import InvalidDataError, ProdutoNotFoundError


class TestEstoqueInicial(unittest.TestCase):
    def setUp(self):
        self.service = LojaService()

    def test_create_produto_sem_estoque_comeca_com_zero(self):
        produto = self.service.create_produto(123, Decimal("59.90"))
        self.assertEqual(produto.estoque, 0)

    def test_create_produto_com_estoque_inicial(self):
        self.service.create_produto(123, Decimal("59.90"), "NORMAL", 20)
        self.assertEqual(self.service.get_estoque(123), 20)

    def test_create_produto_destaque_com_estoque_inicial(self):
        produto = self.service.create_produto(123, Decimal("59.90"), "DESTAQUE", 20)
        self.assertEqual(produto.estoque, 20)
        self.assertEqual(produto.pontuacao, 10)

    def test_create_produto_estoque_inicial_negativo_rejeita_sem_cadastrar(self):
        with self.assertRaises(InvalidDataError) as contexto:
            self.service.create_produto(123, Decimal("59.90"), "NORMAL", -1)
        self.assertEqual(str(contexto.exception), "Estoque inicial não pode ser negativo")
        with self.assertRaises(ProdutoNotFoundError):
            self.service.get_estoque(123)


if __name__ == "__main__":
    unittest.main()
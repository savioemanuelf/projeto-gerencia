import unittest
from decimal import Decimal

from service import LojaService
from service.exceptions import (
    EstoqueInsuficienteError,
    InvalidDataError,
    ProdutoAlreadyExistsError,
    ProdutoNotFoundError,
)


class LojaServiceTestCase(unittest.TestCase):
    def setUp(self):
        self.service = LojaService()


class TestCadastrarProduto(LojaServiceTestCase):
    def test_create_produto_com_codigo_preco_e_estoque_zero(self):
        produto = self.service.create_produto(123, Decimal("59.90"))

        self.assertEqual(produto.codigo, 123)
        self.assertEqual(produto.preco, Decimal("59.90"))
        self.assertEqual(produto.estoque, 0)
        self.assertEqual(self.service.get_estoque(123), 0)

    def test_create_produto_rejeita_codigo_ja_cadastrado(self):
        self.service.create_produto(123, Decimal("59.90"))

        with self.assertRaises(ProdutoAlreadyExistsError):
            self.service.create_produto(123, Decimal("10.00"))

    def test_create_produto_aceita_preco_zero(self):
        produto = self.service.create_produto(123, Decimal("0"))
        self.assertEqual(produto.preco, Decimal("0"))
        self.assertEqual(self.service.get_estoque(123), 0)

    def test_create_produto_rejeita_preco_negativo(self):
        with self.assertRaises(InvalidDataError) as contexto:
            self.service.create_produto(123, Decimal("-1.00"))
        self.assertEqual(str(contexto.exception), "Preço não pode ser negativo")
        with self.assertRaises(ProdutoNotFoundError):
            self.service.get_estoque(123)


class TestConsultarEstoque(LojaServiceTestCase):
    def test_get_estoque_retorna_estoque_correto(self):
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 15)

        self.assertEqual(self.service.get_estoque(123), 15)

    def test_get_estoque_produto_inexistente(self):
        with self.assertRaises(ProdutoNotFoundError):
            self.service.get_estoque(999)


class TestEntradaEstoque(LojaServiceTestCase):
    def test_add_estoque_soma_quantidade(self):
        self.service.create_produto(123, Decimal("59.90"))

        self.assertEqual(self.service.add_estoque(123, 10), 10)
        self.assertEqual(self.service.add_estoque(123, 5), 15)
        self.assertEqual(self.service.get_estoque(123), 15)

    def test_add_estoque_produto_inexistente(self):
        with self.assertRaises(ProdutoNotFoundError):
            self.service.add_estoque(999, 10)

    def test_add_estoque_rejeita_quantidade_zero_ou_negativa(self):
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 5)
        for quantidade in (0, -3):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(InvalidDataError):
                    self.service.add_estoque(123, quantidade)
        self.assertEqual(self.service.get_estoque(123), 5)


class TestSaidaEstoque(LojaServiceTestCase):
    def test_remove_estoque_subtrai_quantidade(self):
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 10)

        self.assertEqual(self.service.remove_estoque(123, 4), 6)
        self.assertEqual(self.service.get_estoque(123), 6)

    def test_remove_estoque_produto_inexistente(self):
        with self.assertRaises(ProdutoNotFoundError):
            self.service.remove_estoque(999, 1)

    def test_remove_estoque_maior_que_estoque_rejeita_sem_alterar(self):
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 5)

        with self.assertRaises(EstoqueInsuficienteError) as contexto:
            self.service.remove_estoque(123, 8)

        self.assertEqual(str(contexto.exception), "Estoque insuficiente para o produto 123")
        self.assertEqual(self.service.get_estoque(123), 5)

    def test_remove_estoque_igual_ao_estoque_zera(self):
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 5)

        self.assertEqual(self.service.remove_estoque(123, 5), 0)

    def test_remove_estoque_rejeita_quantidade_zero_ou_negativa(self):
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 5)
        for quantidade in (0, -3):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(InvalidDataError):
                    self.service.remove_estoque(123, quantidade)
        self.assertEqual(self.service.get_estoque(123), 5)


class TestVenda(LojaServiceTestCase):
    def setUp(self):
        super().setUp()
        self.service.create_produto(123, Decimal("59.90"))
        self.service.add_estoque(123, 15)
        self.service.create_produto(456, Decimal("69.90"))
        self.service.add_estoque(456, 8)

    def test_create_venda_baixa_estoque_e_calcula_total(self):
        venda = self.service.create_venda([(123, 2), (456, 1)])

        self.assertEqual(venda["total"], Decimal("189.70"))
        self.assertEqual(venda["itens"][0]["subtotal"], Decimal("119.80"))
        self.assertEqual(venda["itens"][1]["subtotal"], Decimal("69.90"))
        self.assertEqual(self.service.get_estoque(123), 13)
        self.assertEqual(self.service.get_estoque(456), 7)

    def test_create_venda_produto_inexistente_nao_altera_estoque(self):
        with self.assertRaises(ProdutoNotFoundError):
            self.service.create_venda([(123, 2), (999, 1)])

        self.assertEqual(self.service.get_estoque(123), 15)
        self.assertEqual(self.service.get_estoque(456), 8)

    def test_create_venda_estoque_insuficiente_nao_altera_estoque(self):
        with self.assertRaises(EstoqueInsuficienteError) as contexto:
            self.service.create_venda([(123, 2), (456, 9)])

        self.assertEqual(str(contexto.exception), "Estoque insuficiente para o produto 456")
        self.assertEqual(self.service.get_estoque(123), 15)
        self.assertEqual(self.service.get_estoque(456), 8)

    def test_create_venda_soma_itens_do_mesmo_produto(self):
        with self.assertRaises(EstoqueInsuficienteError):
            self.service.create_venda([(123, 10), (123, 6)])

        self.assertEqual(self.service.get_estoque(123), 15)

    def test_create_venda_rejeita_quantidade_zero_ou_negativa(self):
        for quantidade in (0, -3):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(InvalidDataError):
                    self.service.create_venda([(123, 2), (456, quantidade)])
        self.assertEqual(self.service.get_estoque(123), 15)
        self.assertEqual(self.service.get_estoque(456), 8)

    def test_create_venda_produto_repetido_acima_do_estoque_nao_altera_estoque(self):
           with self.assertRaises(EstoqueInsuficienteError) as contexto:
               self.service.create_venda([(456, 5), (456, 5)])
           self.assertEqual(str(contexto.exception), "Estoque insuficiente para o produto 456")
           self.assertEqual(self.service.get_estoque(456), 8)

if __name__ == "__main__":
    unittest.main()
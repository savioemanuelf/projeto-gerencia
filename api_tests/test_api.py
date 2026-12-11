import os
import unittest

import httpx

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


class LojaApiTestCase(unittest.TestCase):
    def setUp(self):
        self.client = httpx.Client(base_url=BASE_URL, timeout=10)

    def tearDown(self):
        self.client.close()

    def create_produto(self, codigo: int, preco: float = 10.0, estoque: int = 0) -> None:
        response = self.client.post("/loja/produto", json={"codigo": codigo, "preco": preco})
        self.assertEqual(response.status_code, 201)
        if estoque:
            response = self.client.put(f"/loja/produto/{codigo}/entrada", json={"quantidade": estoque})
            self.assertEqual(response.status_code, 200)


class TestCadastrarProdutoApi(LojaApiTestCase):
    def test_post_produto_retorna_201(self):
        response = self.client.post("/loja/produto", json={"codigo": 1001, "preco": 59.90})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["codigo"], 1001)
        self.assertEqual(response.json()["estoque"], 0)

    def test_post_produto_duplicado_retorna_409(self):
        self.create_produto(1002)

        response = self.client.post("/loja/produto", json={"codigo": 1002, "preco": 10.0})

        self.assertEqual(response.status_code, 409)

    def test_post_produto_preco_negativo_retorna_400(self):
        response = self.client.post("/loja/produto", json={"codigo": 1003, "preco": -1.0})

        self.assertEqual(response.status_code, 400)


class TestConsultarEstoqueApi(LojaApiTestCase):
    def test_get_estoque_retorna_200(self):
        self.create_produto(2001, estoque=7)

        response = self.client.get("/loja/produto/2001/estoque")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"codigo": 2001, "estoque": 7})

    def test_get_estoque_produto_inexistente_retorna_404(self):
        response = self.client.get("/loja/produto/2999/estoque")

        self.assertEqual(response.status_code, 404)


class TestEntradaEstoqueApi(LojaApiTestCase):
    def test_put_entrada_soma_estoque(self):
        self.create_produto(3001, estoque=5)

        response = self.client.put("/loja/produto/3001/entrada", json={"quantidade": 3})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["estoque"], 8)

    def test_put_entrada_quantidade_zero_retorna_400(self):
        self.create_produto(3002)

        response = self.client.put("/loja/produto/3002/entrada", json={"quantidade": 0})

        self.assertEqual(response.status_code, 400)


class TestSaidaEstoqueApi(LojaApiTestCase):
    def test_put_saida_subtrai_estoque(self):
        self.create_produto(4001, estoque=5)

        response = self.client.put("/loja/produto/4001/saida", json={"quantidade": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["estoque"], 3)

    def test_put_saida_maior_que_estoque_retorna_409(self):
        self.create_produto(4002, estoque=5)

        response = self.client.put("/loja/produto/4002/saida", json={"quantidade": 8})

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"erro": "Estoque insuficiente para o produto 4002"})
        self.assertEqual(self.client.get("/loja/produto/4002/estoque").json()["estoque"], 5)


class TestVendaApi(LojaApiTestCase):
    def test_post_venda_retorna_201_e_baixa_estoque(self):
        self.create_produto(5001, preco=59.90, estoque=15)
        self.create_produto(5002, preco=69.90, estoque=8)

        response = self.client.post(
            "/loja/venda",
            json={"itens": [{"codigo": 5001, "quantidade": 2}, {"codigo": 5002, "quantidade": 1}]},
        )

        self.assertEqual(response.status_code, 201)
        self.assertAlmostEqual(response.json()["total"], 189.70)
        self.assertEqual(self.client.get("/loja/produto/5001/estoque").json()["estoque"], 13)
        self.assertEqual(self.client.get("/loja/produto/5002/estoque").json()["estoque"], 7)

    def test_post_venda_estoque_insuficiente_retorna_409(self):
        self.create_produto(5003, estoque=3)

        response = self.client.post("/loja/venda", json={"itens": [{"codigo": 5003, "quantidade": 4}]})

        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.client.get("/loja/produto/5003/estoque").json()["estoque"], 3)

    def test_post_venda_produto_repetido_acima_do_estoque_retorna_409(self):
        self.create_produto(5004, estoque=8)
        response = self.client.post(
            "/loja/venda",
            json={"itens": [{"codigo": 5004, "quantidade": 5}, {"codigo": 5004, "quantidade": 5}]},
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json(), {"erro": "Estoque insuficiente para o produto 5004"})
        self.assertEqual(self.client.get("/loja/produto/5004/estoque").json()["estoque"], 8)

if __name__ == "__main__":
    unittest.main()

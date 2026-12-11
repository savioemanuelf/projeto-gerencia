import os
import unittest

import httpx

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


class TestEstoqueInicialApi(unittest.TestCase):
    def setUp(self):
        self.client = httpx.Client(base_url=BASE_URL, timeout=10)

    def tearDown(self):
        self.client.close()

    def test_post_produto_com_estoque_inicial(self):
        response = self.client.post(
            "/loja/produto",
            json={"codigo": 6001, "preco": 59.90, "tipo": "NORMAL", "estoque": 20},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["estoque"], 20)
        self.assertEqual(self.client.get("/loja/produto/6001/estoque").json()["estoque"], 20)

    def test_post_produto_sem_estoque_comeca_com_zero(self):
        response = self.client.post("/loja/produto", json={"codigo": 6002, "preco": 10.0})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["estoque"], 0)

    def test_post_produto_estoque_inicial_negativo_retorna_400(self):
        response = self.client.post(
            "/loja/produto",
            json={"codigo": 6003, "preco": 10.0, "estoque": -1},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"erro": "Estoque inicial não pode ser negativo"})
        self.assertEqual(self.client.get("/loja/produto/6003/estoque").status_code, 404)


if __name__ == "__main__":
    unittest.main()
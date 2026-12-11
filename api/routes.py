from fastapi import APIRouter, Depends, status

from api.dependencies import get_loja_service
from api.schemas import (
    EstoqueResponse,
    ItemVendaResponse,
    ProdutoCreateRequest,
    ProdutoResponse,
    QuantidadeRequest,
    VendaRequest,
    VendaResponse,
    ReajusteRequest,
)
from service import LojaService, Produto

router = APIRouter(prefix="/loja")


@router.post("/produto", status_code=status.HTTP_201_CREATED, response_model=ProdutoResponse, response_model_exclude_none=True)
def create_produto(
    request: ProdutoCreateRequest,
    service: LojaService = Depends(get_loja_service),
):
    produto = service.create_produto(request.codigo, request.preco, request.tipo, request.estoque)
    return _to_produto_response(produto)


@router.get("/produto/{codigo}/estoque", response_model=EstoqueResponse)
def get_estoque(codigo: int, service: LojaService = Depends(get_loja_service)):
    estoque = service.get_estoque(codigo)
    return EstoqueResponse(codigo=codigo, estoque=estoque)


@router.put("/produto/{codigo}/entrada", response_model=EstoqueResponse)
def add_estoque(
    codigo: int,
    request: QuantidadeRequest,
    service: LojaService = Depends(get_loja_service),
):
    estoque = service.add_estoque(codigo, request.quantidade)
    return EstoqueResponse(codigo=codigo, estoque=estoque)


@router.put("/produto/{codigo}/saida", response_model=EstoqueResponse)
def remove_estoque(
    codigo: int,
    request: QuantidadeRequest,
    service: LojaService = Depends(get_loja_service),
):
    estoque = service.remove_estoque(codigo, request.quantidade)
    return EstoqueResponse(codigo=codigo, estoque=estoque)


@router.post("/venda", status_code=status.HTTP_201_CREATED, response_model=VendaResponse)
def create_venda(
    request: VendaRequest,
    service: LojaService = Depends(get_loja_service),
):
    venda = service.create_venda([(item.codigo, item.quantidade) for item in request.itens])
    return VendaResponse(
        total=float(venda["total"]),
        itens=[
            ItemVendaResponse(
                codigo=i["codigo"],
                quantidade=i["quantidade"],
                subtotal=float(i["subtotal"]),
                estoque=i["estoque"],
            )
            for i in venda["itens"]
        ],
    )


@router.put(
    "/produto/reajuste",
    response_model=list[ProdutoResponse],
    response_model_exclude_none=True,
)
def apply_reajuste(
    request: ReajusteRequest,
    service: LojaService = Depends(get_loja_service),
):
    produtos = service.apply_reajuste(request.taxa)
    return [_to_produto_response(produto) for produto in produtos]


def _to_produto_response(produto: Produto) -> ProdutoResponse:
    return ProdutoResponse(
        codigo=produto.codigo,
        preco=float(produto.preco),
        estoque=produto.estoque,
        tipo=produto.tipo.value,
        pontuacao=getattr(produto, "pontuacao", None),
    )

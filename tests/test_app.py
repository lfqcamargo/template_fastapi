from __future__ import annotations

from http import HTTPStatus


def test_app_root(client):
    """
    Testa se a aplicação está rodando e responde na rota raiz
    """
    response = client.get("/")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"message": "API is running", "docs": "/docs"}


def test_app_docs_available(client):
    """
    Testa se a documentação está disponível
    """
    response = client.get("/docs")
    assert response.status_code == HTTPStatus.OK

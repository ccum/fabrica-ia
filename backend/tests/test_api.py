from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import crear_app

CAFE = {"fecha": "2026-01-10", "descripcion": "Café ficticio", "tipo": "gasto", "monto": "12.50"}


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(crear_app())


def test_salud(cliente: TestClient) -> None:
    assert cliente.get("/api/salud").json() == {"estado": "ok"}


def test_crea_y_lista_del_mas_reciente_al_mas_antiguo(cliente: TestClient) -> None:
    creado = cliente.post("/api/movimientos", json=CAFE)
    cliente.post("/api/movimientos", json={**CAFE, "fecha": "2026-02-01"})

    assert creado.status_code == 201
    assert creado.json()["monto"] == "12.50"
    assert creado.json()["moneda"] == "PEN"
    fechas = [m["fecha"] for m in cliente.get("/api/movimientos").json()]
    assert fechas == ["2026-02-01", "2026-01-10"]


def test_devuelve_siempre_dos_decimales(cliente: TestClient) -> None:
    creado = cliente.post("/api/movimientos", json={**CAFE, "monto": "1500"})
    assert creado.json()["monto"] == "1500.00"


@pytest.mark.parametrize(
    "cambio",
    [{"monto": "0"}, {"monto": "1.999"}, {"descripcion": "  "}, {"moneda": "EUR"}, {"extra": 1}],
)
def test_rechaza_datos_invalidos(cliente: TestClient, cambio: dict[str, Any]) -> None:
    assert cliente.post("/api/movimientos", json={**CAFE, **cambio}).status_code == 422
    assert cliente.get("/api/movimientos").json() == []

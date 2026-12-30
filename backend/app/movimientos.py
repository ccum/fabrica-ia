"""Movimientos de dinero: modelo, almacén y rutas.

El almacén vive en memoria para que el kit funcione sin base de datos.
Cámbialo por uno persistente implementando los mismos métodos.
"""

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Tipo(StrEnum):
    ingreso = "ingreso"
    gasto = "gasto"


class Moneda(StrEnum):
    pen = "PEN"
    usd = "USD"


class MovimientoNuevo(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    fecha: date
    descripcion: str = Field(min_length=1, max_length=200)
    tipo: Tipo
    moneda: Moneda = Moneda.pen
    monto: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

    @field_validator("monto")
    @classmethod
    def con_dos_decimales(cls, monto: Decimal) -> Decimal:
        return monto.quantize(Decimal("0.01"))


class Movimiento(MovimientoNuevo):
    id: UUID


class Almacen:
    def __init__(self) -> None:
        self._movimientos: list[Movimiento] = []

    def agregar(self, nuevo: MovimientoNuevo) -> Movimiento:
        movimiento = Movimiento(id=uuid4(), **nuevo.model_dump())
        self._movimientos.append(movimiento)
        return movimiento

    def listar(self) -> list[Movimiento]:
        return sorted(self._movimientos, key=lambda m: m.fecha, reverse=True)


def obtener_almacen(request: Request) -> Almacen:
    almacen: Almacen = request.app.state.almacen
    return almacen


AlmacenDep = Annotated[Almacen, Depends(obtener_almacen)]
router = APIRouter(prefix="/api/movimientos", tags=["movimientos"])


@router.get("")
def listar(almacen: AlmacenDep) -> list[Movimiento]:
    return almacen.listar()


@router.post("", status_code=201)
def crear(nuevo: MovimientoNuevo, almacen: AlmacenDep) -> Movimiento:
    return almacen.agregar(nuevo)

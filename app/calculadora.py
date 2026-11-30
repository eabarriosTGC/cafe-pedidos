from dataclasses import dataclass
from datetime import date, datetime
from typing import Callable
from zoneinfo import ZoneInfo

from app import menu

UMBRAL_DESCUENTO = 50_000
CUPONES = {"CAFE10": 10_000}


class PedidoInvalido(Exception):
    pass


@dataclass(frozen=True)
class Item:
    codigo: str
    cantidad: int


@dataclass(frozen=True)
class Resumen:
    subtotal: int
    descuento: int
    total: int


def hoy_en_bogota() -> date:
    return datetime.now(ZoneInfo("America/Bogota")).date()


class CalculadoraPedido:
    def __init__(self, hoy: Callable[[], date] = hoy_en_bogota):
        self.hoy = hoy  # inyectable para fijar la fecha en las pruebas

    def calcular(self, items: list[Item], cupon: str | None = None) -> Resumen:
        if not items:
            raise PedidoInvalido("El pedido no tiene productos")
        subtotal = 0
        cantidades: dict[str, int] = {}
        for item in items:
            if item.cantidad < 1:
                raise PedidoInvalido(f"Cantidad inválida para {item.codigo}")
            producto = menu.buscar(item.codigo)
            if producto is None:
                raise PedidoInvalido(f"No existe el producto {item.codigo}")
            cantidades[item.codigo] = cantidades.get(item.codigo, 0) + item.cantidad
            precio = producto.precio
            if producto.codigo == "CAFE_CASA" and self.hoy().weekday() == 1:
                precio //= 2
            subtotal += precio * item.cantidad
        for codigo, cantidad in cantidades.items():
            if cantidad > 10:
                raise PedidoInvalido(f"Máximo 10 unidades de {codigo}")
        descuento = subtotal // 10 if subtotal >= UMBRAL_DESCUENTO else 0
        if cupon is not None:
            if cupon not in CUPONES:
                raise PedidoInvalido("Cupón inválido")
            descuento = min(subtotal, descuento + CUPONES[cupon])
        return Resumen(subtotal, descuento, subtotal - descuento)


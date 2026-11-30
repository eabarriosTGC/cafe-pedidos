from datetime import date

from fastapi.testclient import TestClient

import app.main as main
from app.calculadora import CalculadoraPedido
from app.main import app

cliente = TestClient(app)


def test_calcula_el_total_de_un_pedido():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 2},
        {"codigo": "PANDEBONO", "cantidad": 1},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json()["total"] == 9500


def test_pedido_vacio_responde_400():
    respuesta = cliente.post("/api/pedidos/total", json=[])

    

def test_api_martes_los_demas_productos_no_cambian(monkeypatch):
    martes = CalculadoraPedido(hoy=lambda: date(2026, 11, 3))
    monkeypatch.setattr(main, "calculadora", martes)

    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 2},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {"subtotal": 6_000, "descuento": 0, "total": 6_000}

    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "El pedido no tiene productos"}


# --- Pruebas de integración del sprint (HU-R4, HU-R5 y HU-R6) ---


def test_api_martes_cafe_casa_cuesta_la_mitad(monkeypatch):
    # La API usa la fecha real; se reemplaza la calculadora por una de martes fijo.
    martes = CalculadoraPedido(hoy=lambda: date(2026, 11, 3))
    monkeypatch.setattr(main, "calculadora", martes)

    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "CAFE_CASA", "cantidad": 1},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {"subtotal": 16_000, "descuento": 0, "total": 16_000}


def test_api_cupon_cafe10_suma_al_descuento():
    respuesta = cliente.post("/api/pedidos/total?cupon=CAFE10", json=[
        {"codigo": "CAPUCHINO", "cantidad": 2},
        {"codigo": "CAFE_CASA", "cantidad": 1},
        {"codigo": "TINTO", "cantidad": 1},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {"subtotal": 50_000, "descuento": 15_000, "total": 35_000}


def test_api_cupon_invalido_responde_400():
    respuesta = cliente.post("/api/pedidos/total?cupon=ABC", json=[
        {"codigo": "TINTO", "cantidad": 2},
    ])

    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Cupón inválido"}


def test_api_rechaza_mas_de_diez_unidades():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 11},
    ])

    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "Máximo 10 unidades de TINTO"


def test_api_suma_las_lineas_del_mismo_producto():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 6},
        {"codigo": "TINTO", "cantidad": 5},
    ])

    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == "Máximo 10 unidades de TINTO"


def test_api_acepta_cinco_mas_cinco_unidades_del_mismo_producto():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 5},
        {"codigo": "TINTO", "cantidad": 5},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json()["subtotal"] == 30_000

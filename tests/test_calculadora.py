from datetime import date

import pytest

from app.calculadora import CalculadoraPedido, Item, PedidoInvalido

# Día fijo: lunes 2 de noviembre de 2026.
# Así la prueba da el mismo resultado cualquier día que se ejecute.
LUNES = date(2026, 11, 2)
calculadora = CalculadoraPedido(hoy=lambda: LUNES)


def test_suma_precio_por_cantidad():  # R1
    r = calculadora.calcular([Item("TINTO", 2), Item("PANDEBONO", 1)])

    assert r.subtotal == 9_500
    assert r.descuento == 0
    assert r.total == 9_500


def test_pedido_vacio_es_invalido():  # R2
    with pytest.raises(PedidoInvalido, match="no tiene productos"):
        calculadora.calcular([])


def test_cantidad_cero_es_invalida():  # R2
    with pytest.raises(PedidoInvalido):
        calculadora.calcular([Item("TINTO", 0)])


def test_producto_inexistente_es_invalido():
    with pytest.raises(PedidoInvalido, match="TE_VERDE"):
        calculadora.calcular([Item("TE_VERDE", 1)])


def test_justo_en_el_umbral_hay_descuento():  # R3: 50.000 exactos
    r = calculadora.calcular([
        Item("CAFE_CASA", 1),   # 32.000
        Item("CAPUCHINO", 2),   # 15.000
        Item("TINTO", 1),       #  3.000
    ])

    assert r.subtotal == 50_000
    assert r.descuento == 5_000
    assert r.total == 45_000


def test_poco_antes_del_umbral_no_hay_descuento():  # R3: 49.500
    r = calculadora.calcular([
        Item("CAFE_CASA", 1),   # 32.000
        Item("PANDEBONO", 5),   # 17.500
    ])

    assert r.subtotal == 49_500
    assert r.descuento == 0


# --- HU-R6: máximo 10 unidades por producto ---


def test_diez_unidades_es_el_maximo_permitido():  # R6
    r = calculadora.calcular([Item("TINTO", 10)])

    assert r.subtotal == 30_000


def test_once_unidades_superan_el_limite():  # R6
    with pytest.raises(PedidoInvalido, match="Máximo 10 unidades de TINTO"):
        calculadora.calcular([Item("TINTO", 11)])


def test_cantidades_del_mismo_producto_en_varias_lineas_se_suman():  # R6
    with pytest.raises(PedidoInvalido, match="Máximo 10 unidades de TINTO"):
        calculadora.calcular([Item("TINTO", 6), Item("TINTO", 5)])


def test_el_limite_es_por_producto_no_por_pedido():  # R6
    r = calculadora.calcular([Item("TINTO", 10), Item("PANDEBONO", 10)])

    assert r.subtotal == 65_000  # 30.000 + 35.000


# --- HU-R5: cupón CAFE10 ---


def test_cupon_cafe10_se_suma_al_descuento_de_r3():  # R5
    r = calculadora.calcular([
        Item("CAPUCHINO", 2),   # 15.000
        Item("CAFE_CASA", 1),   # 32.000
        Item("TINTO", 1),       #  3.000
    ], cupon="CAFE10")

    assert r.subtotal == 50_000   # sin cambios por el cupón
    assert r.descuento == 15_000  # 5.000 de R3 + 10.000 del cupón
    assert r.total == 35_000


def test_cupon_no_deja_el_total_negativo():  # R5
    r = calculadora.calcular([
        Item("TINTO", 2),       # 6.000
        Item("PANDEBONO", 1),   # 3.500
    ], cupon="CAFE10")

    assert r.subtotal == 9_500
    assert r.descuento == 9_500   # el descuento se limita al subtotal
    assert r.total == 0


def test_cupon_desconocido_es_invalido():  # R5
    with pytest.raises(PedidoInvalido, match="Cupón inválido"):
        calculadora.calcular([Item("TINTO", 2)], cupon="ABC")


def test_sin_cupon_se_mantiene_el_descuento_de_r3():  # R5
    r = calculadora.calcular([
        Item("CAPUCHINO", 2),
        Item("CAFE_CASA", 1),
        Item("TINTO", 1),
    ], cupon=None)

    assert r.descuento == 5_000
    assert r.total == 45_000


# --- HU-R4: café de la casa a mitad de precio los martes ---
# Día fijo: martes 3 de noviembre de 2026 (hora de Bogotá).
MARTES = date(2026, 11, 3)
calculadora_martes = CalculadoraPedido(hoy=lambda: MARTES)


def test_martes_cafe_casa_cuesta_la_mitad():  # R4
    r = calculadora_martes.calcular([Item("CAFE_CASA", 1)])

    assert r.subtotal == 16_000
    assert r.descuento == 0
    assert r.total == 16_000


def test_lunes_cafe_casa_mantiene_su_precio():  # R4
    r = calculadora.calcular([Item("CAFE_CASA", 1)])

    assert r.subtotal == 32_000


def test_martes_los_demas_productos_no_cambian():  # R4
    r = calculadora_martes.calcular([Item("TINTO", 2)])

    assert r.subtotal == 6_000


def test_martes_descuento_r3_se_calcula_sobre_el_subtotal_rebajado():  # R4
    r = calculadora_martes.calcular([Item("CAFE_CASA", 4)])

    # 4 × 16.000 = 64.000, no 4 × 32.000 = 128.000
    assert r.subtotal == 64_000
    assert r.descuento == 6_400
    assert r.total == 57_600


def test_martes_poco_antes_del_umbral_no_hay_descuento():  # R4 + R3
    r = calculadora_martes.calcular([Item("CAFE_CASA", 3)])

    # 3 × 16.000 = 48.000: el subtotal rebajado no alcanza el umbral
    assert r.subtotal == 48_000
    assert r.descuento == 0
    assert r.total == 48_000


# --- Valores límite agregados en la rama test/limites-sprint ---
MIERCOLES = date(2026, 11, 4)
calculadora_miercoles = CalculadoraPedido(hoy=lambda: MIERCOLES)


def test_cupon_en_pedido_de_exactamente_10000_deja_el_total_en_cero():  # R5
    r = calculadora.calcular([
        Item("TINTO", 1),       #  3.000
        Item("PANDEBONO", 2),   #  7.000
    ], cupon="CAFE10")

    assert r.subtotal == 10_000
    assert r.descuento == 10_000
    assert r.total == 0


def test_cupon_en_pedido_de_10500_deja_un_total_de_500():  # R5
    r = calculadora.calcular([
        Item("CAPUCHINO", 1),   # 7.500
        Item("TINTO", 1),       # 3.000
    ], cupon="CAFE10")

    assert r.subtotal == 10_500
    assert r.descuento == 10_000
    assert r.total == 500


def test_cinco_mas_cinco_unidades_en_dos_lineas_es_valido():  # R6
    r = calculadora.calcular([Item("TINTO", 5), Item("TINTO", 5)])

    assert r.subtotal == 30_000


def test_miercoles_cafe_casa_vuelve_a_su_precio_normal():  # R4
    r = calculadora_miercoles.calcular([Item("CAFE_CASA", 1)])

    assert r.subtotal == 32_000



# --- Casos de las tablas del taller y decisión sobre el cupón ---


def test_martes_dos_tintos_cuestan_6000():  # R4
    r = calculadora_martes.calcular([Item("TINTO", 2)])

    assert r.subtotal == 6_000
    assert r.total == 6_000


def test_cupon_en_minusculas_no_es_valido():  # R5: los cupones distinguen mayúsculas
    with pytest.raises(PedidoInvalido, match="Cupón inválido"):
        calculadora.calcular([Item("TINTO", 2)], cupon="cafe10")
        

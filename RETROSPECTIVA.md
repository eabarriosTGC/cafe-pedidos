# Retrospectiva del sprint R4-R6

**Equipo:** LinuxeroGuajiro (@eabarriosTGC), modalidad unipersonal (los cuatro roles).
**Repositorio:** <https://github.com/eabarriosTGC/cafe-pedidos>
**Tag del sprint:** `v1.1.0`

## 1. ¿En qué momento una prueba los salvó de subir un error?

En dos momentos concretos:

- `test_cupon_no_deja_el_total_negativo` obligó a limitar el descuento del cupón
  con `min(subtotal, ...)`. Sin esa prueba, el pedido de $9.500 con CAFE10 habría
  dado un total de **-$500** en lugar de $0.
- Al resolver el conflicto de R6 con R4 y R5 en `app/calculadora.py`, correr las
  21 pruebas antes del commit de merge confirmó que la resolución conservaba la
  rebaja de los martes, el descuento de R3, el cupón y el límite de 10 unidades.
  Una resolución que hubiera dejado solo una de las dos versiones habría fallado.

Si no hubiera existido esa suite, el caso límite del cupón y la pérdida de alguna
regla durante el merge habrían llegado a `main`.

## 2. ¿Dónde apareció el conflicto de merge, entre qué historias y cómo lo resolvieron?

Aparecieron dos conflictos reales:

1. **R5 contra R4** en `tests/test_calculadora.py`: ambas ramas agregaban sus
   pruebas al final del archivo. Se conservaron los dos bloques y se verificó con
   `pytest` (17 pruebas en verde).
2. **R6 contra R4 + R5** en `app/calculadora.py` y `tests/test_calculadora.py`:
   R6 insertaba la validación de cantidades justo en la línea que R4 modificaba
   para aplicar el precio de martes. Se resolvió combinando ambas: acumular
   cantidades, calcular el precio con la rebaja del martes, sumar al subtotal y
   después validar el máximo de 10. `pytest` quedó en 21 passed antes del commit
   `merge: integra main en R6 y resuelve conflicto conservando R4, R5 y R6`.

## 3. ¿Cuánto tardó un cambio desde el merge hasta estar en producción?

Los cuatro merges a `main` terminaron el job de CD en verde entre **20 y 31
segundos** (del run `4a7ff01` al `ac08070`; el último tardó 31 s:
<https://github.com/eabarriosTGC/cafe-pedidos/actions/runs/46182468542>).

El despliegue a Render está **pendiente**: no se conectó la cuenta, así que
`cd.yml` ejecuta las pruebas y omite el despliegue con un aviso. Al agregar
`RENDER_DEPLOY_HOOK_URL` y `APP_URL`, el mismo pipeline desplegará y hará la
prueba de humo; el tiempo real incluirá el arranque del plan Free de Render.

## 4. ¿Qué comentó un revisor que mejoró el código de otra persona?

En el PR de R5 (#6) la revisión señaló que la prueba de integración solo cubría
el cupón inválido. A partir de ese comentario se agregó
`test_api_cupon_cafe10_suma_al_descuento` en `tests/test_api.py`, que verifica por
la URL el caso feliz ($50.000 → descuento $15.000 → total $35.000). También se
revisó que `min(subtotal, ...)` mantuviera el total en 0 y que el parámetro
`cupon` llegara como query param de FastAPI.

## 5. Si repitieran el sprint, ¿qué cambiarían en el orden de integración de los PR?

Integraríamos primero **R6** (validación central del bucle), luego **R4** (cambio
del precio) y después **R5** (firma y descuento), dejando el PR de QA al final.
Así los cambios estructurales entran antes y los conflictos quedan en bloques más
pequeños. También dividiríamos las pruebas en archivos por historia
(`test_r4.py`, `test_r5.py`, `test_r6.py`) para evitar conflictos al final de un
mismo archivo.

## Evidencia

- Repositorio: <https://github.com/eabarriosTGC/cafe-pedidos>
- Issues: [#2 R4](https://github.com/eabarriosTGC/cafe-pedidos/issues/2),
  [#3 R5](https://github.com/eabarriosTGC/cafe-pedidos/issues/3),
  [#4 R6](https://github.com/eabarriosTGC/cafe-pedidos/issues/4)
- PRs: [#5 R4](https://github.com/eabarriosTGC/cafe-pedidos/pull/5),
  [#6 R5](https://github.com/eabarriosTGC/cafe-pedidos/pull/6),
  [#7 R6](https://github.com/eabarriosTGC/cafe-pedidos/pull/7),
  [#8 QA](https://github.com/eabarriosTGC/cafe-pedidos/pull/8)
- PR de QA en rojo antes de integrar las historias: run
  <https://github.com/eabarriosTGC/cafe-pedidos/actions/runs/46181629167>
- Último CD en verde: run
  <https://github.com/eabarriosTGC/cafe-pedidos/actions/runs/46182468542>
- Tag: <https://github.com/eabarriosTGC/cafe-pedidos/releases/tag/v1.1.0>

# Café La Montaña · API de pedidos

Proyecto de ejemplo de la clase **Automatización de pruebas y despliegue continuo**.
Una API en Python (FastAPI) que calcula el total de los pedidos de una cafetería,
con pruebas automáticas (pytest), integración continua (GitHub Actions) y
despliegue continuo en Render.

Incluye las reglas R1 a R6. El sprint R4-R6 se desarrolló con TDD, una rama por
historia, pull requests, integración continua y despliegue continuo.

## Equipo y roles del sprint

Sprint resuelto en modalidad **unipersonal**: **LinuxeroGuajiro (@eabarriosTGC)**
asume los cuatro roles. Como GitHub no permite aprobar el pull request propio,
la revisión se deja documentada como comentario y la integración se hace con la
cuenta administradora; es la única excepción al flujo de revisión por otra persona.

| Rol | Responsabilidades | Programa | Revisa el PR de |
| --- | --- | --- | --- |
| Integrador (DevOps) | Crea el repositorio, protege `main`, configura CI/CD y Render, vigila el pipeline | HU-R6 | HU-R5 |
| Desarrollador 1 | Implementa su historia con TDD y abre su PR | HU-R4 | HU-R6 |
| Desarrollador 2 | Implementa su historia con TDD y abre su PR | HU-R5 | HU-R4 |
| Calidad y producto (QA/PO) | Crea los Issues, escribe las pruebas de integración de la API y conduce la demo | `tests/test_api.py` | Pruebas unitarias |

## Reglas de negocio

| Regla | Descripción | Ejemplo |
| --- | --- | --- |
| R1 | El total es la suma de precio × cantidad | 2 tintos + 1 pandebono = $9.500 |
| R2 | Un pedido vacío o con cantidad menor que 1 es inválido | HTTP 400 |
| R3 | 10% de descuento desde $50.000 | $60.000 → $54.000 |
| R4 | Los martes (hora de Bogotá) el café de la casa cuesta la mitad | $32.000 → $16.000 |
| R5 | Cupón `CAFE10`: $10.000 de descuento después de R3; el total nunca es negativo | $50.000 → $35.000 |
| R6 | Máximo 10 unidades por producto, sumando las líneas repetidas | 6 + 5 tintos → HTTP 400 |

## Estructura

```text
cafe-pedidos/
├── app/
│   ├── __init__.py
│   ├── menu.py            productos y precios
│   ├── calculadora.py     reglas de negocio R1 a R6
│   └── main.py            API HTTP con FastAPI
├── tests/
│   ├── test_calculadora.py   19 pruebas unitarias
│   └── test_api.py           7 pruebas de integración
├── .github/workflows/
│   ├── ci.yml             pruebas en cada pull request
│   └── cd.yml             pruebas + despliegue en Render tras cada merge a main
├── Dockerfile
├── .dockerignore
├── .gitignore
├── pyproject.toml         configuración de pytest
├── requirements.txt       dependencias de producción
└── requirements-dev.txt   dependencias para desarrollo y pruebas
```

## Ejecutar en local

Requisitos: Python 3.12 o superior (probado con 3.13).

```bash
python -m venv .venv
source .venv/bin/activate          # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt

pytest                             # 26 passed
uvicorn app.main:app --reload      # http://localhost:8000/docs
```

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| GET | `/api/menu` | Lista de productos |
| POST | `/api/pedidos/total` | Total de un pedido; cuerpo: `[{"codigo":"TINTO","cantidad":2}]`; cupón opcional en `?cupon=CAFE10` |
| GET | `/health` | `{"status":"UP"}`; lo usan Render y el pipeline |
| GET | `/info` | Commit desplegado (`RENDER_GIT_COMMIT`), o `local` |

```bash
curl -X POST http://localhost:8000/api/pedidos/total \
  -H "Content-Type: application/json" \
  -d '[{"codigo":"TINTO","cantidad":2},{"codigo":"PANDEBONO","cantidad":1}]'
# {"subtotal":9500,"descuento":0,"total":9500}

curl -X POST "http://localhost:8000/api/pedidos/total?cupon=CAFE10" \
  -H "Content-Type: application/json" \
  -d '[{"codigo":"TINTO","cantidad":2},{"codigo":"PANDEBONO","cantidad":1}]'
# {"subtotal":9500,"descuento":9500,"total":0}

curl -X POST "http://localhost:8000/api/pedidos/total?cupon=ABC" \
  -H "Content-Type: application/json" \
  -d '[{"codigo":"TINTO","cantidad":2}]'
# HTTP 400 {"detail":"Cupón inválido"}
```

## Docker

```bash
docker build -t cafe-pedidos .
docker run --rm -p 8000:8000 cafe-pedidos
```

## Configurar CI/CD (resumen)

1. Sube el proyecto a un repositorio de GitHub y abre un primer pull request para que corra `ci.yml`.
2. **Settings → Branches**: protege `main` exigiendo pull request y el check `Pruebas`.
3. En **Render**: New → Web Service → este repositorio, Docker, plan Free,
   Health Check Path `/health`. Luego **Settings → Auto-Deploy: Off** y copia el **Deploy Hook**.
4. En GitHub, **Settings → Secrets and variables → Actions**:
   - Secret `RENDER_DEPLOY_HOOK_URL` = la URL del deploy hook (es un secreto).
   - Variable `APP_URL` = la URL pública del servicio, sin `/` al final.
5. Cada merge a `main` corre las pruebas y, si pasan, despliega ese mismo commit y
   verifica con una prueba de humo que `/info` muestre el commit nuevo.

> **Estado de Render:** al cierre del sprint el servicio aún no está conectado
> (no se agregaron `RENDER_DEPLOY_HOOK_URL` ni `APP_URL`). Por eso `cd.yml`
> comprueba la configuración y, si faltan esos valores, corre las pruebas y omite
> el despliegue con un mensaje explícito. Al agregar el secreto y la variable,
> el mismo workflow despliega y hace la prueba de humo sin tocar el código.

El paso a paso completo está en el documento de la clase.

## Notas

- Al correr `pytest` puede aparecer un aviso de deprecación del `TestClient`; no afecta el resultado.
- En el plan Free de Render el servicio se duerme tras 15 minutos sin tráfico y tarda
  cerca de un minuto en despertar.

## Sprint R4-R6

| Historia | Issue | Rama | PR | Revisión |
| --- | --- | --- | --- | --- |
| HU-R4 · café a mitad de precio los martes | #2 | `feature/R4-martes` | #5 | Rol Desarrollador 2 |
| HU-R5 · cupón CAFE10 | #3 | `feature/R5-cupon` | #6 | Rol Desarrollador 1 |
| HU-R6 · máximo 10 unidades | #4 | `feature/R6-limite` | #7 | Rol Integrador |
| Pruebas de integración de la API | #2–#4 | `test/api-sprint` | #8 | Rol QA/PO |

Cada rama de historia tiene un commit `test:` **antes** del `feat:` que pone la
prueba en verde. El PR de QA/PO se mantuvo en rojo hasta integrar las tres
historias y se actualizó con `git merge main` antes de fusionarlo.

### Conflicto de merge resuelto

Aparecieron dos conflictos reales, ambos al integrar una historia con `main`:

1. **R5 contra R4** en `tests/test_calculadora.py`: las dos ramas agregaban
   pruebas al final del archivo. Se conservaron ambos bloques.
2. **R6 contra R4 + R5** en `app/calculadora.py` y `tests/test_calculadora.py`:
   R6 insertaba la validación justo donde R4 cambiaba el cálculo del precio.
   Se resolvió combinando la rebaja de martes, la acumulación de cantidades y el
   límite de 10; `pytest` quedó en verde (21 pruebas) antes del commit de merge.

### Estado del sprint

- `main` protegida: PR obligatorio, 1 aprobación y check `Pruebas`.
- 26 pruebas en verde (19 unitarias + 7 de integración).
- Etiqueta de versión: [`v1.1.0`](https://github.com/eabarriosTGC/cafe-pedidos/releases/tag/v1.1.0).
- Despliegue en Render: pendiente de conectar la cuenta; ver la nota en
  «Configurar CI/CD».
- Retrospectiva: [`RETROSPECTIVA.md`](RETROSPECTIVA.md).

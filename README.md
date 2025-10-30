# TALLER PRÁCTICO INTEGRADOR — Pipeline Completo de Testing (Flask + Pytest + Coverage + Behave + Locust)

**Autor:** Jann

Este proyecto implementa una API REST de inventario con Flask y un pipeline de pruebas con `pytest` (y `coverage`), pruebas BDD con `behave` y pruebas de carga con `locust`. Incluye paginación con `flask-paginate` y persistencia con SQLite via `Flask‑SQLAlchemy`.

---

## 1) Preparación del entorno (Poetry)

```bash
# 1. Instalar Poetry (si no lo tienes)
#   Linux/Mac:  curl -sSL https://install.python-poetry.org | python3 -
#   Windows:    https://python-poetry.org/docs/#installation

# 2. Instalar dependencias
poetry install
```

> La estructura respeta `src/` con el paquete `inventario/`, y carpetas `tests/` y `features/`.

---

## 2) Ejecutar la API de Flask

```bash
poetry run python app.py
```
La API correrá por defecto en `http://localhost:5000` con base de datos SQLite `inventario.db`.

### Endpoints
- `POST /api/productos`  — Crea producto con JSON: `{"nombre": str, "precio": float, "stock": int}`
- `GET /api/productos?page=1&per_page=5` — Lista productos con paginación
- `PUT /api/productos/<id>/stock` — Actualiza **stock**. Body: `{"stock": int}`
- `DELETE /api/productos/<id>` — Elimina producto
- `GET /health` — Healthcheck

---

## 3) Pruebas unitarias + Cobertura (pytest + coverage)

```bash
poetry run pytest
# Abre el reporte HTML:
#   htmlcov/index.html
```
> Objetivo: **≥ 85%** de cobertura. Está configurado en `.toml` para fallar por debajo del umbral.

---

## 4) Pruebas BDD (Behave)

```bash
# Ejecutar escenarios
poetry run behave

# Reporte HTML (usa el plugin behave-html-formatter)
poetry run behave -f html -o reports/behave_report.html
```
Los 5 escenarios se encuentran en `features/inventario.feature` y los steps en `features/steps/inventario_steps.py`.

---

## 5) Pruebas de carga (Locust)

1. API corriendo: `poetry run python app.py`
2. Abrir Locust con:
   ```bash
   poetry run locust -f locustfile.py --host=http://localhost:5000
   ```
3. En la UI (http://localhost:8089), usar:
   - Número de usuarios: **50**
   - Tasa de arranque (*spawn rate*): **2**
   - Duración: **5 minutos** (puedes detener manualmente)
4. Exporta estadísticas desde la interfaz: **Download Data**.

> `locustfile.py` define tareas con pesos, `wait_time=between(1, 3)` y valida respuestas con `response.raise_for_status()`.

---

## 6) Colección Postman (opcional)

Importa `postman_collection.json` en Postman para pruebas manuales rápidas.

---

## Notas técnicas
- Patrón **Application Factory** para facilitar tests.
- Base de datos SQLite en archivo `inventario.db` (producción local) y SQLite en memoria en tests/behave.
- Paginación JSON con `flask-paginate` (+ `get_page_args`), incluyendo metadatos.



<img width="1850" height="964" alt="behave-report" src="https://github.com/user-attachments/assets/8315f95d-e5da-4066-b5b7-7cdf3d17ab9a" />

<img width="1845" height="806" alt="locus" src="https://github.com/user-attachments/assets/fa3eaf51-98bd-484a-8e89-68adfd99e0cd" />

<img width="1329" height="235" alt="pytest" src="https://github.com/user-attachments/assets/971b1e87-ae2c-4a4a-bce9-095b207bc3e1" />





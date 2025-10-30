import json
import pytest
from inventario import create_app, db, Product

@pytest.fixture()
def client():
    app = create_app(testing=True)
    app.config.update(TESTING=True)
    with app.app_context():
        db.create_all()
    with app.test_client() as client:
        yield client

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"

def test_crear_producto_exitoso(client):
    payload = {"nombre": "Teclado", "precio": 10.5, "stock": 4}
    r = client.post("/api/productos", json=payload)
    assert r.status_code == 201
    data = r.get_json()
    assert data["nombre"] == "Teclado"
    assert data["stock"] == 4

def test_crear_producto_campos_faltantes(client):
    r = client.post("/api/productos", json={"nombre": "Mouse"})
    assert r.status_code == 400

def test_listado_paginado(client):
    # Insertar 12 productos
    for i in range(12):
        client.post("/api/productos", json={"nombre": f"Item{i}", "precio": i+1, "stock": i})
    r = client.get("/api/productos?page=2&per_page=5")
    assert r.status_code == 200
    data = r.get_json()
    assert len(data["items"]) == 5
    assert data["pagination"]["page"] == 2
    assert data["pagination"]["per_page"] == 5
    assert data["pagination"]["total"] >= 12

def test_actualizar_stock_y_no_encontrado(client):
    # Crear
    r = client.post("/api/productos", json={"nombre": "Monitor", "precio": 70, "stock": 2})
    pid = r.get_json()["id"]
    # Actualizar correcto
    r2 = client.put(f"/api/productos/{pid}/stock", json={"stock": 10})
    assert r2.status_code == 200
    assert r2.get_json()["stock"] == 10
    # Error por id inexistente
    r3 = client.put("/api/productos/9999/stock", json={"stock": 1})
    assert r3.status_code == 404

def test_eliminar_producto(client):
    r = client.post("/api/productos", json={"nombre": "USB", "precio": 5, "stock": 7})
    pid = r.get_json()["id"]
    r2 = client.delete(f"/api/productos/{pid}")
    assert r2.status_code == 200
    r3 = client.delete(f"/api/productos/{pid}")
    assert r3.status_code == 404

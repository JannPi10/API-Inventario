from locust import HttpUser, task, between
import random

class InventoryUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # Warm-up: listar productos para simular una "autenticación" inicial o handshake
        with self.client.get("/api/productos", name="GET /api/productos (warmup)", catch_response=True) as r:
            try:
                r.raise_for_status()
            except Exception as e:
                r.failure(str(e))

    @task(3)
    def list_products(self):
        page = random.randint(1, 2)
        per_page = 5
        with self.client.get(f"/api/productos?page={page}&per_page={per_page}", name="GET /api/productos", catch_response=True) as r:
            try:
                r.raise_for_status()
            except Exception as e:
                r.failure(str(e))

    @task(1)
    def create_and_update_product(self):
        # Crear
        payload = {"nombre": f"ItemLocust{random.randint(1000,9999)}", "precio": random.random()*100, "stock": 1}
        with self.client.post("/api/productos", json=payload, name="POST /api/productos", catch_response=True) as r:
            try:
                r.raise_for_status()
            except Exception as e:
                r.failure(str(e))
                return
        pid = r.json().get("id")

        # Actualizar stock
        with self.client.put(f"/api/productos/{pid}/stock", json={"stock": 2}, name="PUT /api/productos/{id}/stock", catch_response=True) as r2:
            try:
                r2.raise_for_status()
            except Exception as e:
                r2.failure(str(e))

        # Eliminar
        with self.client.delete(f"/api/productos/{pid}", name="DELETE /api/productos/{id}", catch_response=True) as r3:
            try:
                r3.raise_for_status()
            except Exception as e:
                r3.failure(str(e))

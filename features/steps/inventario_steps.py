from behave import given, when, then
from inventario import create_app, db, Product

@given("la API de inventario está inicializada")
def step_init_api(context):
    app = create_app(testing=True)
    app.config.update(TESTING=True)
    context.app = app
    context.client = app.test_client()
    with app.app_context():
        db.create_all()

@when('creo un producto con nombre "{nombre}", precio {precio:f} y stock {stock:d}')
def step_create_ok(context, nombre, precio, stock):
    context.response = context.client.post("/api/productos",
                                           json={"nombre": nombre, "precio": precio, "stock": stock})

@when('creo un producto solo con nombre "{nombre}"')
def step_create_bad(context, nombre):
    context.response = context.client.post("/api/productos", json={"nombre": nombre})

@then("la respuesta debe ser codigo {codigo:d}")
def step_assert_status(context, codigo):
    assert context.response.status_code == codigo, context.response.get_data(as_text=True)

@then('el cuerpo contiene el nombre "{nombre}"')
def step_body_has_name(context, nombre):
    assert context.response.get_json()["nombre"] == nombre

@given("existen 12 productos de prueba")
def step_seed_products(context):
    for i in range(12):
        context.client.post("/api/productos", json={"nombre": f"Demo{i}", "precio": i + 0.5, "stock": i})

@when("consulto la lista de productos pagina {page:d} con {per_page:d} por pagina")
def step_get_page(context, page, per_page):
    context.response = context.client.get(f"/api/productos?page={page}&per_page={per_page}")

@then("el listado debe tener {n:d} elementos")
def step_assert_len(context, n):
    assert len(context.response.get_json()["items"]) == n

@given('existe el producto "{nombre}" con stock {stock:d}')
def step_create_specific(context, nombre, stock):
    context.response = context.client.post("/api/productos", json={"nombre": nombre, "precio": 1.0, "stock": stock})
    context.pid = context.response.get_json()["id"]

@when("actualizo el stock a {nuevo:d}")
def step_update_stock(context, nuevo):
    context.response = context.client.put(f"/api/productos/{context.pid}/stock", json={"stock": nuevo})

@then("el stock en la respuesta es {valor:d}")
def step_stock_is(context, valor):
    assert context.response.get_json()["stock"] == valor

@when("elimino el producto con id {pid:d}")
def step_delete(context, pid):
    context.response = context.client.delete(f"/api/productos/{pid}")

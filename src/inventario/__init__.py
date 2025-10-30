from flask import Flask, jsonify, request, Blueprint
from flask_sqlalchemy import SQLAlchemy
from flask_paginate import get_page_args
from datetime import datetime
import math

db = SQLAlchemy()

class Product(db.Model):
    __tablename__ = "productos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), unique=True, nullable=False)
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "precio": self.precio,
            "stock": self.stock,
            "creado_en": self.creado_en.isoformat()
        }

def paginate_query(query, page, per_page):
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    pages = math.ceil(total / per_page) if per_page else 1
    return items, total, pages

def create_app(testing: bool = False):
    app = Flask(__name__)
    if testing:
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    else:
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventario.db"

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JSON_SORT_KEYS"] = False

    db.init_app(app)

    api = Blueprint("api", __name__)

    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    @api.route("/api/productos", methods=["POST"])
    def crear_producto():
        data = request.get_json(silent=True) or {}
        nombre = data.get("nombre")
        precio = data.get("precio")
        stock = data.get("stock")

        if nombre is None or precio is None or stock is None:
            return jsonify({"error": "Campos requeridos: nombre, precio, stock"}), 400

        try:
            precio = float(precio)
            stock = int(stock)
        except (TypeError, ValueError):
            return jsonify({"error": "Tipos inválidos para precio/stock"}), 400

        if price_is_negative := (precio < 0):
            return jsonify({"error": "El precio no puede ser negativo"}), 400
        if stock < 0:
            return jsonify({"error": "El stock no puede ser negativo"}), 400

        # Verificar unicidad por nombre (simple)
        existente = Product.query.filter_by(nombre=nombre).first()
        if existente:
            return jsonify({"error": "Producto ya existe"}), 409

        p = Product(nombre=nombre, precio=precio, stock=stock)
        db.session.add(p)
        db.session.commit()
        return jsonify(p.to_dict()), 201

    @api.route("/api/productos", methods=["GET"])
    def listar_productos():
        page, per_page, _ = get_page_args()
        try:
            page = int(page) if page else 1
            per_page = int(per_page) if per_page else 5
        except ValueError:
            page, per_page = 1, 5

        per_page = max(1, min(per_page, 100))
        q = Product.query.order_by(Product.id.asc())
        items, total, pages = paginate_query(q, page, per_page)

        return jsonify({
            "items": [i.to_dict() for i in items],
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "pages": pages
            }
        }), 200

    @api.route("/api/productos/<int:pid>/stock", methods=["PUT"])
    def actualizar_stock(pid: int):
        data = request.get_json(silent=True) or {}
        if "stock" not in data:
            return jsonify({"error": "Campo requerido: stock"}), 400
        try:
            stock = int(data["stock"])
        except (TypeError, ValueError):
            return jsonify({"error": "Stock inválido"}), 400
        if stock < 0:
            return jsonify({"error": "Stock no puede ser negativo"}), 400

        p = Product.query.get(pid)
        if not p:
            return jsonify({"error": "Producto no encontrado"}), 404

        p.stock = stock
        db.session.commit()
        return jsonify(p.to_dict()), 200

    @api.route("/api/productos/<int:pid>", methods=["DELETE"])
    def eliminar_producto(pid: int):
        p = Product.query.get(pid)
        if not p:
            return jsonify({"error": "Producto no encontrado"}), 404
        db.session.delete(p)
        db.session.commit()
        return jsonify({"message": "Producto eliminado", "id": pid}), 200

    app.register_blueprint(api)

    # Crear tablas la primera vez
    with app.app_context():
        db.create_all()

    return app

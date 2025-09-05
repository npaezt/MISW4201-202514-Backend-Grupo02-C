import json
from unittest import TestCase
from faker import Faker
from faker.generator import random

from modelos import db, Usuario, Proveedor, IngredienteProveedor
from app import app


class TestIngredienteProveedor(TestCase):
    def setUp(self):
        self.data_factory = Faker()
        self.client = app.test_client()

        # Crear usuario
        nombre_usuario = 'test_' + self.data_factory.name()
        contrasena = 'T1$' + self.data_factory.word()
        import hashlib
        contrasena_encriptada = hashlib.md5(contrasena.encode('utf-8')).hexdigest()

        usuario_nuevo = Usuario(usuario=nombre_usuario, contrasena=contrasena_encriptada)
        db.session.add(usuario_nuevo)
        db.session.commit()

        usuario_login = {"usuario": nombre_usuario, "contrasena": contrasena}
        solicitud_login = self.client.post(
            "/login",
            data=json.dumps(usuario_login),
            headers={'Content-Type': 'application/json'}
        )

        respuesta_login = json.loads(solicitud_login.get_data())
        self.token = respuesta_login["token"]
        self.usuario_id = respuesta_login["id"]

        # Crear proveedor para asociar ingredientes
        proveedor = Proveedor(
            nombre=self.data_factory.company(),
            nit=random.randint(1, 9999999),
            telefono=random.randint(1000, 9999),
            correo=self.data_factory.email(),
            direccion=self.data_factory.address(),
            calidad_precio=random.randint(1, 5),
            usuario=self.usuario_id
        )
        db.session.add(proveedor)
        db.session.commit()
        self.proveedor = proveedor

        self.ingredientes_creados = []

    def tearDown(self):
        for ingrediente in self.ingredientes_creados:
            ingr = IngredienteProveedor.query.get(ingrediente.id)
            if ingr:
                db.session.delete(ingr)
                db.session.commit()

        prov = Proveedor.query.get(self.proveedor.id)
        if prov:
            db.session.delete(prov)
            db.session.commit()

        usuario_login = Usuario.query.get(self.usuario_id)
        db.session.delete(usuario_login)
        db.session.commit()

    def test_crear_ingrediente(self):
        # Datos de prueba
        nombre = self.data_factory.word()
        precio_unitario = float(random.randint(100, 5000))

        nuevo_ingrediente = {
            "nombre": nombre,
            "precio_unitario": precio_unitario,
            "proveedor_id": self.proveedor.id
        }

        endpoint = f"/proveedores/{self.proveedor.id}/ingredientes"
        headers = {
            'Content-Type': 'application/json',
            "Authorization": f"Bearer {self.token}"
        }

        resultado = self.client.post(endpoint, data=json.dumps(nuevo_ingrediente), headers=headers)

        datos_respuesta = json.loads(resultado.get_data())
        ingrediente = IngredienteProveedor.query.get(datos_respuesta['id'])
        self.ingredientes_creados.append(ingrediente)

        self.assertEqual(resultado.status_code, 201)
        self.assertEqual(datos_respuesta['nombre'], ingrediente.nombre)
        self.assertEqual(float(datos_respuesta['precio_unitario']), float(ingrediente.precio_unitario))
        self.assertEqual(int(datos_respuesta['proveedor_id']), int(ingrediente.proveedor_id))
        self.assertIsNotNone(datos_respuesta['id'])
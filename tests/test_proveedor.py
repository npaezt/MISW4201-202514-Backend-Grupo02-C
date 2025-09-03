import json
import hashlib
from unittest import TestCase

from faker import Faker
from faker.generator import random
from modelos import db, Usuario, Proveedor

from app import app


class TestProveedor(TestCase):

    def setUp(self):
        self.data_factory = Faker()
        self.client = app.test_client()
        
        nombre_usuario = 'test_' + self.data_factory.name()
        contrasena = 'T1$' + self.data_factory.word()
        contrasena_encriptada = hashlib.md5(contrasena.encode('utf-8')).hexdigest()
        
        # Se crea el usuario para identificarse en la aplicación
        usuario_nuevo = Usuario(usuario=nombre_usuario, contrasena=contrasena_encriptada)
        db.session.add(usuario_nuevo)
        db.session.commit()

        
        usuario_login = {
            "usuario": nombre_usuario,
            "contrasena": contrasena
        }

        solicitud_login = self.client.post("/login",
                                                data=json.dumps(usuario_login),
                                                headers={'Content-Type': 'application/json'})

        respuesta_login = json.loads(solicitud_login.get_data())

        self.token = respuesta_login["token"]
        self.usuario_id = respuesta_login["id"]
        
        self.proveedores_creados = []
        
    
    def tearDown(self):
        for proveedor_creados in self.proveedores_creados:
            proveedor = Proveedor.query.get(proveedor_creados.id)
            db.session.delete(proveedor)
            db.session.commit()
            
        usuario_login = Usuario.query.get(self.usuario_id)
        db.session.delete(usuario_login)
        db.session.commit()

    def test_crear_proveedor(self):
        #Crear los datos del proveedor
        nombre = self.data_factory.sentence()
        nit = random.randint(1,500)
        telefono = random.randint(1,500)
        correo = self.data_factory.email()
        direccion = self.data_factory.address()
        calidad_precio = random.randint(1,5)
        usuario = self.usuario_id

        #Crear el json con el proveedor a crear
        nuevo_proveedor = {
            "nombre": nombre,
            "nit": nit,
            "telefono": telefono,
            "correo": correo,
            "direccion": direccion,
            "calidad_precio": calidad_precio,
            "usuario": usuario
        }

        #Definir endpoint, encabezados y hacer el llamado
        endpoint_proveedores = "/proveedores/{}".format(self.usuario_id)
        headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
        
        resultado_nuevo_proveedor = self.client.post(endpoint_proveedores,
                                                   data=json.dumps(nuevo_proveedor),
                                                   headers=headers)
                                                   
        #Obtener los datos de respuesta y dejarlos un objeto json y en el objeto a comparar
        datos_respuesta = json.loads(resultado_nuevo_proveedor.get_data())
        proveedor = Proveedor.query.get(datos_respuesta['id'])
        self.proveedores_creados.append(proveedor)

        #Verificar que el llamado fue exitoso y que el objeto recibido tiene los datos iguales a los creados
        self.assertEqual(resultado_nuevo_proveedor.status_code, 200)
        self.assertEqual(datos_respuesta['nombre'], proveedor.nombre)
        self.assertEqual(int(datos_respuesta['nit']), int(proveedor.nit))
        self.assertEqual(int(datos_respuesta['telefono']), int(proveedor.telefono))
        self.assertEqual(datos_respuesta['correo'], proveedor.correo)
        self.assertEqual(datos_respuesta['direccion'], proveedor.direccion)
        self.assertEqual(int(datos_respuesta['calidad_precio']), int(proveedor.calidad_precio))
        self.assertIsNotNone(datos_respuesta['id'])

    def test_dar_proveedor(self):
        #Crear los datos del proveedor
        nombre = self.data_factory.sentence()
        nit = random.randint(1,500)
        telefono = random.randint(1,500)
        correo = self.data_factory.email()
        direccion = self.data_factory.address()
        calidad_precio = random.randint(1,5)
        usuario = self.usuario_id

        #Crear el proveedor
        proveedor = Proveedor(
            nombre = nombre,
            nit = nit,
            telefono = telefono,
            correo = correo,
            direccion = direccion,
            calidad_precio = calidad_precio,
            usuario = usuario
        )
        db.session.add(proveedor)
        db.session.commit()
        self.proveedores_creados.append(proveedor)

        #Definir endpoint, encabezados y hacer el llamado
        endpoint_proveedores = "/proveedor/{}".format(proveedor.id)
        headers = {'Content-Type': 'application/json', "Authorization": "Bearer {}".format(self.token)}
        
        resultado_consulta_proveedor = self.client.get(endpoint_proveedores,
                                                   headers=headers)
                                                   
        #Obtener los datos de respuesta y dejarlos un objeto json y en el objeto a comparar
        datos_respuesta = json.loads(resultado_consulta_proveedor.get_data())

        #Verificar que el llamado fue exitoso y que el objeto recibido tiene los datos iguales a los creados
        self.assertEqual(resultado_consulta_proveedor.status_code, 200)
        self.assertEqual(datos_respuesta['nombre'], proveedor.nombre)
        self.assertEqual(int(datos_respuesta['nit']), int(proveedor.nit))
        self.assertEqual(int(datos_respuesta['telefono']), int(proveedor.telefono))
        self.assertEqual(datos_respuesta['correo'], proveedor.correo)
        self.assertEqual(datos_respuesta['direccion'], proveedor.direccion)
        self.assertEqual(int(datos_respuesta['calidad_precio']), int(proveedor.calidad_precio))
        self.assertIsNotNone(datos_respuesta['id'])

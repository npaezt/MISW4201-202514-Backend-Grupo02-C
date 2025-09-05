from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_restful import Api

from modelos import db
from vistas import \
    VistaIngrediente, VistaIngredientes, \
    VistaReceta, VistaRecetas, \
    VistaSignIn, VistaLogIn, VistaPing, \
    VistaProveedores,  VistaProveedor, VistaIngredientesProveedor
    

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///dbapp.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'frase-secreta'
app.config['PROPAGATE_EXCEPTIONS'] = True

app_context = app.app_context()
app_context.push()

db.init_app(app)
db.create_all()

cors = CORS(app)

api = Api(app)
api.add_resource(VistaPing, '/', '/ping')
api.add_resource(VistaSignIn, '/signin')
api.add_resource(VistaLogIn, '/login')
api.add_resource(VistaIngredientes, '/ingredientes')
api.add_resource(VistaIngrediente, '/ingrediente/<int:id_ingrediente>')
api.add_resource(VistaRecetas, '/recetas/<int:id_usuario>')
api.add_resource(VistaReceta, '/receta/<int:id_receta>')
api.add_resource(VistaProveedores, '/proveedores/<int:id_usuario>')
api.add_resource(VistaProveedor, '/proveedor/<int:id_proveedor>')
api.add_resource(VistaIngredientesProveedor, '/proveedores/<int:id_proveedor>/ingredientes')

jwt = JWTManager(app)

if __name__ == '__main__':
    app.run(host='localhost', port=5001, debug=True)

from sanic import Sanic
from sanic.response import text
from verso.host.routes import health
from verso.host.routes import library


def create_app(name: str = "verso") -> Sanic:
    app = Sanic(name)
    app.blueprint(health.bp)
    return app
   

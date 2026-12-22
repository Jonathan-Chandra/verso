from sanic import Sanic

from verso.routes import health


def create_app(name: str = "verso") -> Sanic:
    app = Sanic(name)
    app.blueprint(health.bp)
    return app
   

from pathlib import Path

from sanic import Sanic
from sqlalchemy.orm import sessionmaker

from verso.adapters.db.engine import create_db_engine
from verso.adapters.db.models import Base
from verso.routes import health


def create_app(db_path: Path, name: str = "verso") -> Sanic:
    app = Sanic(name)
    
    @app.before_server_start
    async def open_db(app: Sanic) -> None:
        engine = create_db_engine(db_path)
        Base.metadata.create_all(engine)
        app.ctx.engine = engine
        app.ctx.Session = sessionmaker(bind=engine)
        
    @app.after_server_stop
    async def close_db(app: Sanic) -> None:
        app.ctx.engine.dispose()
    app.blueprint(health.bp)
    return app

  

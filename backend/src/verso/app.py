from sanic import Sanic
from sanic.response import text

app = Sanic("verso")

def create_app() -> Sanic:
    return app

@app.get("/health")
async def health(request):
    return text("OK")
   

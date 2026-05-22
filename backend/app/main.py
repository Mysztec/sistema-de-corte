from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

from app.config import FRONTEND_DIR
from app.api import rotas_corte, rotas_sobras, rotas_csv

app = FastAPI(title="Otimizador Mysztec")

# Montar os ficheiros estáticos (HTML, CSS, JS)
app.mount(
    "/static",
    StaticFiles(directory=os.path.join(FRONTEND_DIR, "static")),
    name="static"
)

templates = Jinja2Templates(
    directory=os.path.join(FRONTEND_DIR, "templates")
)

# Registar os módulos (Rotas)
app.include_router(rotas_corte.router, tags=["Corte"])
app.include_router(rotas_sobras.router, tags=["Sobras"])
app.include_router(rotas_csv.router, tags=["CSV"])

# Rota Principal para aceder ao Frontend
@app.get("/")
def home(request: Request):
    # Adicionei 'request=request' e 'name=' para evitar confusão de argumentos
    return templates.TemplateResponse(
        request=request, 
        name="index.html"
    )
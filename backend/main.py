import csv
import io
import json
import logging
from typing import List
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database import SessionLocal, init_db, Simulacao
from backend.optimizer import executar_otimizacao

# Configuração de Logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("IsolaOpt")

init_db()

app = FastAPI(title="IsolaOpt - Otimização de Isolamento Térmico", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ParametrosEntrada(BaseModel):
    nome_cenario: str = Field(..., min_length=2, example="Galpão Logístico - PU")
    material: str = Field(..., example="Poliuretano (PU)")
    area_m2: float = Field(..., gt=0, example=500.0)
    delta_t: float = Field(..., gt=0, example=12.0)
    horas_ano: float = Field(..., gt=0, le=8760, example=4380.0)
    tarifa_kwh: float = Field(..., gt=0, example=0.88)
    cop: float = Field(..., gt=0, example=3.2)
    r_paredes: float = Field(..., gt=0, example=0.45)
    k_isolante: float = Field(..., gt=0, example=0.024)
    custo_m3: float = Field(..., gt=0, example=850.0)
    taxa_juros: float = Field(..., gt=0, lt=1, example=0.10)
    vida_util: int = Field(..., gt=0, le=50, example=15)
    x_max: float = Field(0.30, gt=0, le=1.0, example=0.30)

@app.get("/", response_class=HTMLResponse)
def servir_frontend():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/calcular")
def calcular_e_salvar(dados: ParametrosEntrada, db: Session = Depends(get_db)):
    try:
        logger.info(f"Iniciando cálculo de otimização para cenário: {dados.nome_cenario}")
        resultado = executar_otimizacao(dados.model_dump())

        registro = Simulacao(
            nome_cenario=dados.nome_cenario,
            material=dados.material,
            area_m2=dados.area_m2,
            delta_t=dados.delta_t,
            horas_ano=dados.horas_ano,
            tarifa_kwh=dados.tarifa_kwh,
            cop=dados.cop,
            r_paredes=dados.r_paredes,
            k_isolante=dados.k_isolante,
            custo_m3=dados.custo_m3,
            taxa_juros=dados.taxa_juros,
            vida_util=dados.vida_util,
            x_max=dados.x_max,
            x_otimo_cm=resultado["x_otimo_cm"],
            custo_total_otimo_anual=resultado["custo_total_otimo_anual"],
            custo_sem_isolamento_anual=resultado["custo_sem_isolamento_anual"],
            economia_anual=resultado["economia_anual"],
            payback_anos=resultado["payback_anos"],
            segunda_derivada_val=resultado["segunda_derivada_val"]
        )
        db.add(registro)
        db.commit()
        db.refresh(registro)

        return {"id": registro.id, "resultado": resultado}
    except Exception as e:
        logger.error(f"Erro no cálculo de otimização: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Erro ao processar otimização: {str(e)}")

@app.get("/api/historico")
def listar_historico(db: Session = Depends(get_db)):
    registros = db.query(Simulacao).order_by(Simulacao.criado_em.desc()).all()
    return registros

@app.delete("/api/historico/{sim_id}")
def deletar_simulacao(sim_id: int, db: Session = Depends(get_db)):
    reg = db.query(Simulacao).filter(Simulacao.id == sim_id).first()
    if not reg:
        raise HTTPException(status_code=404, detail="Simulação não encontrada.")
    db.delete(reg)
    db.commit()
    return {"mensagem": "Registro removido com sucesso."}

@app.get("/api/exportar/csv")
def exportar_csv(db: Session = Depends(get_db)):
    registros = db.query(Simulacao).all()
    output = io.StringIO()
    writer = csv.writer(output)
    
    colunas = [
        "id", "nome_cenario", "material", "area_m2", "delta_t", "horas_ano",
        "tarifa_kwh", "cop", "r_paredes", "k_isolante", "custo_m3",
        "taxa_juros", "vida_util", "x_max", "x_otimo_cm",
        "custo_total_otimo_anual", "economia_anual", "payback_anos"
    ]
    writer.writerow(colunas)
    for r in registros:
        writer.writerow([getattr(r, col) for col in colunas])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=simulacoes_isolamento.csv"}
    )

@app.post("/api/importar/json")
async def importar_json(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        conteudo = await file.read()
        lista_cenarios = json.loads(conteudo.decode("utf-8"))
        if not isinstance(lista_cenarios, list):
            raise ValueError("O arquivo JSON deve conter uma lista de cenários.")
        
        importados = 0
        for item in lista_cenarios:
            params = ParametrosEntrada(**item)
            res = executar_otimizacao(params.model_dump())
            reg = Simulacao(
                **params.model_dump(),
                x_otimo_cm=res["x_otimo_cm"],
                custo_total_otimo_anual=res["custo_total_otimo_anual"],
                custo_sem_isolamento_anual=res["custo_sem_isolamento_anual"],
                economia_anual=res["economia_anual"],
                payback_anos=res["payback_anos"],
                segunda_derivada_val=res["segunda_derivada_val"]
            )
            db.add(reg)
            importados += 1
        db.commit()
        return {"mensagem": f"{importados} cenários importados e otimizados com sucesso."}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Falha na importação: {str(e)}")
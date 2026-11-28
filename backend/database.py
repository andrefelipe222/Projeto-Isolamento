from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./isolamento.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Simulacao(Base):
    __tablename__ = "simulacoes"

    id = Column(Integer, primary_key=True, index=True)
    nome_cenario = Column(String, index=True)
    material = Column(String)
    area_m2 = Column(Float)
    delta_t = Column(Float)
    horas_ano = Column(Float)
    tarifa_kwh = Column(Float)
    cop = Column(Float)
    r_paredes = Column(Float)
    k_isolante = Column(Float)
    custo_m3 = Column(Float)
    taxa_juros = Column(Float)
    vida_util = Column(Integer)
    x_max = Column(Float)
    
    # Resultados calculados
    x_otimo_cm = Column(Float)
    custo_total_otimo_anual = Column(Float)
    custo_sem_isolamento_anual = Column(Float)
    economia_anual = Column(Float)
    payback_anos = Column(Float)
    segunda_derivada_val = Column(Float)
    criado_em = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)
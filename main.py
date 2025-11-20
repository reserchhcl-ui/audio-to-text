from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
import shutil
import os
import uuid

from app.database import engine, Base, get_db
from app import models, schemas
from app.ml import ml_services

# Cria as tabelas no banco de dados na inicialização
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Hospital Voice-to-Text API",
    description="API para transcrição de evoluções médicas usando Whisper local",
    version="1.0.0"
)

# --- Endpoints Pacientes ---

@app.post("/pacientes/", response_model=schemas.PacienteResponse)
def criar_paciente(paciente: schemas.PacienteCreate, db: Session = Depends(get_db)):
    db_paciente = db.query(models.Paciente).filter(models.Paciente.cpf == paciente.cpf).first()
    if db_paciente:
        raise HTTPException(status_code=400, detail="CPF já cadastrado")
    
    novo_paciente = models.Paciente(**paciente.model_dump())
    db.add(novo_paciente)
    db.commit()
    db.refresh(novo_paciente)
    return novo_paciente

@app.get("/pacientes/", response_model=List[schemas.PacienteResponse])
def listar_pacientes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    pacientes = db.query(models.Paciente).offset(skip).limit(limit).all()
    return pacientes

@app.get("/pacientes/{paciente_id}", response_model=schemas.PacienteCompletoResponse)
def obter_paciente(paciente_id: int, db: Session = Depends(get_db)):
    paciente = db.query(models.Paciente).filter(models.Paciente.id == paciente_id).first()
    if paciente is None:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")
    return paciente

# --- Endpoint de Transcrição e Registro ---

@app.post("/evolucoes/audio/", response_model=schemas.EvolucaoResponse)
async def registrar_evolucao_por_audio(
    paciente_id: int = Form(...),
    crm_medico: str = Form(...),
    tipo_registro: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Validar Paciente
    paciente = db.query(models.Paciente).filter(models.Paciente.id == paciente_id).first()
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente não encontrado")

    # 2. Salvar arquivo temporariamente
    temp_filename = f"temp_{uuid.uuid4()}.mp3"
    
    try:
        with open(temp_filename, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 3. Processar com Whisper (ML)
        texto_transcrito = ml_services.transcrever_audio(temp_filename)
        
        # 4. Salvar no Banco de Dados
        nova_evolucao = models.EvolucaoMedica(
            paciente_id=paciente_id,
            crm_medico=crm_medico,
            tipo_registro=tipo_registro,
            texto_transcrito=texto_transcrito
        )
        db.add(nova_evolucao)
        db.commit()
        db.refresh(nova_evolucao)
        
        return nova_evolucao

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro no processamento: {str(e)}")
    
    finally:
        # Limpeza: remover arquivo temporário para não encher o disco do servidor
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
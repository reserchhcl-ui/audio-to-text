from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

# --- Schemas de Paciente ---
class PacienteBase(BaseModel):
    nome_completo: str
    cpf: str
    data_nascimento: str

class PacienteCreate(PacienteBase):
    pass

class PacienteResponse(PacienteBase):
    id: int
    class Config:
        from_attributes = True

# --- Schemas de Evolução Médica ---
class EvolucaoBase(BaseModel):
    crm_medico: str
    tipo_registro: str

class EvolucaoCreate(EvolucaoBase):
    texto_transcrito: str
    paciente_id: int

class EvolucaoResponse(EvolucaoBase):
    id: int
    texto_transcrito: str
    data_registro: datetime
    paciente_id: int

    class Config:
        from_attributes = True

# Paciente com histórico completo
class PacienteCompletoResponse(PacienteResponse):
    evolucoes: List[EvolucaoResponse] = []
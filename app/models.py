from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True, index=True)
    nome_completo = Column(String, index=True)
    cpf = Column(String, unique=True, index=True)
    data_nascimento = Column(String) # Simplificado para String neste MVP
    
    evolucoes = relationship("EvolucaoMedica", back_populates="paciente")

class EvolucaoMedica(Base):
    __tablename__ = "evolucoes_medicas"

    id = Column(Integer, primary_key=True, index=True)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"))
    crm_medico = Column(String)
    tipo_registro = Column(String) # Ex: Anamnese, Evolução, Prescrição
    texto_transcrito = Column(Text)
    data_registro = Column(DateTime, default=datetime.utcnow)

    paciente = relationship("Paciente", back_populates="evolucoes")
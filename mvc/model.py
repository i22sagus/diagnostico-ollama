# model.py

import json
import os

class ModeloDiagnostico:
    def __init__(self, config_path="config_dominio.json"):
        # --- Datos Estáticos (Cargados desde el archivo de parametrización) ---
        self.config_path = config_path
        self.dominio = ""
        self.entidad = ""
        self.sintomas_disponibles = []
        self.obs_categoricos_disponibles = []
        self.obs_cuantitativos_disponibles = []
        
        self.cargar_configuracion()

        # --- Estado Dinámico (Entrada del usuario) ---
        self.sintomas_seleccionados = []  # Lista de IDs de síntomas
        self.observables_valores = {}     # Diccionario {id_observable: valor}
        
        # --- Estado de Gestión de Conocimiento ---
        self.modo_conocimiento = "Local"  # Puede ser "Local" o "Web" 
        self.modelo_llm = "Ollama (Llama 3)" # Preparado para tu integración futura
        self.pdfs_locales = []            # Lista de dicts con metadatos de PDFs 
        self.fuentes_web = []             # Lista de fuentes consultadas 

        # --- Estado de Resultados (Salida del LLM) ---
        self.hipotesis = []               # Lista de dicts {nombre, probabilidad, estado} 
        self.diagnostico_final = ""       # Texto del diagnóstico final 
        self.confianza_diagnostico = ""   # Nivel de confianza 
        self.justificacion = ""           # Razón del diagnóstico 

    def cargar_configuracion(self):
        """Lee el archivo JSON y parametriza las opciones disponibles para la vista."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.dominio = data.get("dominio", "Diagnóstico General")
                self.entidad = data.get("entidad_diagnostico", "Sistema")
                self.sintomas_disponibles = data.get("sintomas", [])
                self.obs_categoricos_disponibles = data.get("observables_categoricos", [])
                self.obs_cuantitativos_disponibles = data.get("observables_cuantitativos", [])
        except FileNotFoundError:
            print(f"Error: No se encontró el archivo {self.config_path}. Se usarán listas vacías.")
        except json.JSONDecodeError:
            print(f"Error: El archivo {self.config_path} no es un JSON válido.")

    # --- Métodos para actualizar el estado desde el Controlador ---
    def actualizar_entrada_usuario(self, sintomas, observables):
        self.sintomas_seleccionados = sintomas
        self.observables_valores = observables

    def anadir_pdf(self, ruta, nombre, tamano):
        self.pdfs_locales.append({"ruta": ruta, "nombre": nombre, "tamano": tamano})

    def vaciar_pdfs(self):
        self.pdfs_locales = []

    def set_resultados_llm(self, hipotesis, diagnostico, confianza, justificacion):
        self.hipotesis = hipotesis
        self.diagnostico_final = diagnostico
        self.confianza_diagnostico = confianza
        self.justificacion = justificacion
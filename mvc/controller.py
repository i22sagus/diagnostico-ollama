import os
from PyQt6.QtWidgets import QFileDialog, QMessageBox

class ControladorDiagnostico:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista

        # Conectar botones de la vista principal a los métodos del controlador
        self.vista.btn_evaluar.clicked.connect(self.evaluar_hipotesis)
        self.vista.btn_diagnosticar.clicked.connect(self.generar_diagnostico)
        self.vista.btn_justificacion.clicked.connect(self.mostrar_justificacion)
        self.vista.btn_pdfs.clicked.connect(self.gestionar_pdfs)
        self.vista.btn_web_sources.clicked.connect(self.mostrar_fuentes_web)

        # Conectar botones de la ventana de gestión de PDFs
        self.vista.dialogo_pdfs.btn_anadir.clicked.connect(self.anadir_pdf)
        self.vista.dialogo_pdfs.btn_eliminar.clicked.connect(self.eliminar_pdf)
        self.vista.dialogo_pdfs.btn_vaciar.clicked.connect(self.vaciar_pdfs)

    # =================================================================
    # SIMULADOR LLM (STUB) - PREPARADO PARA OLLAMA A FUTURO
    # =================================================================
    def consultar_llm_stub(self, accion):
        """
        Stub dinámico: Cambia el diagnóstico según la entrada del usuario.
        A futuro, aquí integrarás la petición HTTP a la API de Ollama.
        """
        # 1. Leer estado actual
        sintomas, observables, modo = self.vista.obtener_datos_interfaz()
        self.modelo.actualizar_entrada_usuario(sintomas, observables)

        # Validación básica
        if not sintomas:
            QMessageBox.warning(self.vista, "Aviso", "Por favor, selecciona al menos un síntoma.")
            return False

        # --- LÓGICA DINÁMICA DEL STUB ---
        # Extraemos valores clave de los observables (usando los IDs del JSON)
        temp_gpu = observables.get("oq1", 40) # Temp GPU (por defecto 40)
        ram_gb = observables.get("oq3", 16)   # RAM (por defecto 16)
        tipo_disco = observables.get("oc5", "SSD NVMe M.2") # Tipo de almacenamiento

        # Variables para almacenar el resultado generado por defecto
        diag_text = "La configuración gráfica es demasiado exigente para el hardware actual."
        confianza = "Media (60%)"
        just_text = f"Síntomas observados: {', '.join(sintomas)}. Se recomienda bajar la calidad general o activar tecnologías de escalado."

        # Regla 1: Falta de RAM
        if "s1" in sintomas and ram_gb < 16:
            diag_text = "Cuello de botella por RAM insuficiente."
            confianza = "Alta (90%)"
            just_text = f"El sistema solo cuenta con {ram_gb}GB de RAM. Los juegos modernos suelen requerir 16GB, provocando bajos FPS al usar el archivo de paginación del disco duro."
            
        # Regla 2: Thermal Throttling (Sobrecalentamiento)
        elif ("s2" in sintomas or "s3" in sintomas) and temp_gpu > 85:
            diag_text = "Thermal Throttling (Sobrecalentamiento) en la tarjeta gráfica."
            confianza = "Muy Alta (95%)"
            just_text = f"La temperatura de la GPU es crítica ({temp_gpu}°C). Para evitar daños, la tarjeta reduce drásticamente sus frecuencias de reloj, lo que explica el stuttering y las caídas de FPS."

        # Regla 3: Disco Duro Lento
        elif ("s4" in sintomas or "s2" in sintomas) and "HDD" in tipo_disco:
            diag_text = "Cuello de botella severo por almacenamiento lento (HDD)."
            confianza = "Alta (85%)"
            just_text = "El uso de un disco mecánico (HDD) impide cargar los recursos del juego lo suficientemente rápido. Esto causa tirones (stuttering) y texturas que tardan en cargar (popping)."
            
        # Regla 4: Inestabilidad / Crashes
        elif "s5" in sintomas:
            diag_text = "Inestabilidad crítica del sistema (Crashes)."
            confianza = "Baja (40%)"
            just_text = "Los cierres al escritorio apuntan a un problema mayor: drivers gráficos corruptos, inestabilidad en el overclock de la GPU, o una fuente de alimentación insuficiente."

        # 3. Asignación de Respuestas según la acción solicitada
        if accion == "hipotesis":
            prob_temp = "95%" if temp_gpu > 85 else "15%"
            prob_ram = "90%" if ram_gb < 16 else "10%"
            prob_hdd = "85%" if "HDD" in tipo_disco else "5%"
            
            self.modelo.hipotesis = [
                {"nombre": "Thermal Throttling GPU/CPU", "probabilidad": prob_temp, "estado": "Posible" if temp_gpu > 85 else "Descartada"},
                {"nombre": "Cuello de botella Memoria RAM", "probabilidad": prob_ram, "estado": "Posible" if ram_gb < 16 else "Descartada"},
                {"nombre": "Almacenamiento demasiado lento", "probabilidad": prob_hdd, "estado": "Posible" if "HDD" in tipo_disco else "Descartada"},
                {"nombre": "Configuración gráfica excesiva", "probabilidad": "60%", "estado": "Posible"}
            ]
            
        elif accion == "diagnostico":
            self.modelo.diagnostico_final = diag_text
            self.modelo.confianza_diagnostico = confianza
            
            evidencias = "Documentación en PDFs locales" if modo == "Local" else "PDFs locales y Foros de hardware (Web)"
            self.modelo.justificacion = f"{just_text}\n\nFuentes de evidencia: {evidencias}."
            
            if modo == "Web":
                self.modelo.fuentes_web = [
                    {"titulo": "Foro: Solución a Stuttering y Popping", "url": "https://foro.ejemplo.com/stuttering", "fecha": "2026-03-18"},
                    {"titulo": "Impacto de un SSD en Gaming", "url": "https://hardware.ejemplo.com/ssd-vs-hdd", "fecha": "2026-03-15"}
                ]
            else:
                self.modelo.fuentes_web = []

        return True

    # =================================================================
    # ACCIONES DE LOS BOTONES PRINCIPALES
    # =================================================================
    def evaluar_hipotesis(self):
        if self.consultar_llm_stub("hipotesis"):
            self.vista.dialogo_hipotesis.actualizar_datos(self.modelo.hipotesis)
            self.vista.dialogo_hipotesis.exec()

    def generar_diagnostico(self):
        if self.consultar_llm_stub("diagnostico"):
            self.vista.dialogo_diagnostico.actualizar_datos(self.modelo.diagnostico_final, self.modelo.confianza_diagnostico)
            self.vista.dialogo_diagnostico.exec()

    def mostrar_justificacion(self):
        if not self.modelo.justificacion:
            QMessageBox.information(self.vista, "Info", "Primero debes generar un diagnóstico.")
            return
        self.vista.dialogo_justificacion.actualizar_datos(self.modelo.justificacion)
        self.vista.dialogo_justificacion.exec()

    def gestionar_pdfs(self):
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)
        self.vista.dialogo_pdfs.exec()

    def mostrar_fuentes_web(self):
        _, _, modo = self.vista.obtener_datos_interfaz()
        if modo == "Local":
            QMessageBox.information(self.vista, "Modo Local", "Estás en Modo Local. No se han usado fuentes web.")
            return
            
        self.vista.dialogo_web.actualizar_datos(self.modelo.fuentes_web)
        self.vista.dialogo_web.exec()

    # =================================================================
    # GESTIÓN DE PDFs
    # =================================================================
    def anadir_pdf(self):
        rutas, _ = QFileDialog.getOpenFileNames(self.vista, "Seleccionar PDFs", "", "Archivos PDF (*.pdf)")
        for ruta in rutas:
            nombre = os.path.basename(ruta)
            tamano = os.path.getsize(ruta)
            self.modelo.anadir_pdf(ruta, nombre, tamano)
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)

    def eliminar_pdf(self):
        filas_seleccionadas = set(item.row() for item in self.vista.dialogo_pdfs.tabla.selectedItems())
        # Eliminar en orden inverso para no alterar los índices
        for fila in sorted(filas_seleccionadas, reverse=True):
            del self.modelo.pdfs_locales[fila]
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)

    def vaciar_pdfs(self):
        self.modelo.vaciar_pdfs()
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)
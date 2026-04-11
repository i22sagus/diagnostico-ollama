import os
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from PyQt6.QtCore import QThread, pyqtSignal

# =================================================================
# NUEVO: HILO SECUNDARIO PARA LA IA
# =================================================================
class TrabajadorIA(QThread):
    """
    Este es el 'ayudante' que se va al fondo a esperar a Ollama.
    Al heredar de QThread, no bloquea la interfaz gráfica principal.
    """
    # Creamos una señal para avisar a la interfaz cuando terminemos
    terminado = pyqtSignal(bool, str)

    def __init__(self, modelo):
        super().__init__()
        self.modelo = modelo

    def run(self):
        # Esta función se ejecuta en un procesador paralelo
        exito, mensaje = self.modelo.ejecutar_diagnostico_ia()
        # Avisamos al Hilo Principal enviando los resultados
        self.terminado.emit(exito, mensaje)


class ControladorDiagnostico:
    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista
        self.trabajador_ia = None # Guardamos la referencia al hilo

        # Conectar botones de la vista principal a los métodos del controlador
        self.vista.btn_evaluar.clicked.connect(self.evaluar_hipotesis)
        self.vista.btn_diagnosticar.clicked.connect(self.iniciar_diagnostico_ia)
        self.vista.btn_justificacion.clicked.connect(self.mostrar_justificacion)
        self.vista.btn_pdfs.clicked.connect(self.gestionar_pdfs)
        self.vista.btn_web_sources.clicked.connect(self.mostrar_fuentes_web)

        # Conectar botones de la ventana de gestión de PDFs
        self.vista.dialogo_pdfs.btn_anadir.clicked.connect(self.anadir_pdf)
        self.vista.dialogo_pdfs.btn_eliminar.clicked.connect(self.eliminar_pdf)
        self.vista.dialogo_pdfs.btn_vaciar.clicked.connect(self.vaciar_pdfs)

    # =================================================================
    # INTEGRACIÓN CON OLLAMA (CONCURRENTE)
    # =================================================================
    def iniciar_diagnostico_ia(self):
        """Prepara la interfaz y lanza el hilo secundario."""
        sintomas, observables, modo = self.vista.obtener_datos_interfaz()
        
        # Pasamos también el 'modo' al modelo
        self.modelo.actualizar_entrada_usuario(sintomas, observables, modo)

        if not sintomas:
            QMessageBox.warning(self.vista, "Aviso", "Por favor, selecciona al menos un síntoma antes de consultar a la IA.")
            return

        # --- NUEVO: AVISO AL USUARIO SI NO HAY PDFs ---
        if modo == "Local" and not self.modelo.pdfs_locales:
            QMessageBox.information(
                self.vista, 
                "Diagnóstico sin PDFs", 
                "No se han detectado PDFs aportados. El diagnóstico se realizará utilizando el conocimiento general de la IA sobre hardware y videojuegos."
            )

        # 1. Avisamos visualmente y bloqueamos el botón para no duplicar peticiones
        self.vista.lbl_estado.setText("Estado: Consultando a la IA local (puede tardar varios minutos)...")
        self.vista.btn_diagnosticar.setEnabled(False)
        self.vista.btn_evaluar.setEnabled(False)

        # 2. Creamos el trabajador, lo conectamos a la función final y lo arrancamos
        self.trabajador_ia = TrabajadorIA(self.modelo)
        self.trabajador_ia.terminado.connect(self.finalizar_diagnostico_ia)
        self.trabajador_ia.start()

    def finalizar_diagnostico_ia(self, exito, mensaje):
        """Esta función la llama el TrabajadorIA cuando termina su trabajo."""
        # Restaurar el estado visual de la ventana
        self.vista.lbl_estado.setText("Estado: Motor IA (Ollama) conectado y listo.")
        self.vista.btn_diagnosticar.setEnabled(True)
        self.vista.btn_evaluar.setEnabled(True)

        # Mostrar resultados
        if exito:
            self.vista.dialogo_diagnostico.actualizar_datos(self.modelo.diagnostico_final, self.modelo.confianza_diagnostico)
            self.vista.dialogo_diagnostico.exec()
        else:
            QMessageBox.critical(self.vista, "Error de IA", mensaje)

    # =================================================================
    # RESTO DE FUNCIONES
    # =================================================================
    def evaluar_hipotesis(self):
        self.modelo.hipotesis = [
            {"nombre": "Análisis inteligente centralizado", "probabilidad": "Gestionado por Ollama", "estado": "En proceso"},
            {"nombre": "Evaluación de métricas de Hardware", "probabilidad": "Alta", "estado": "Delegado a la IA"}
        ]
        self.vista.dialogo_hipotesis.actualizar_datos(self.modelo.hipotesis)
        self.vista.dialogo_hipotesis.exec()

    def mostrar_justificacion(self):
        if not self.modelo.justificacion:
            QMessageBox.information(self.vista, "Info", "Primero debes generar un diagnóstico con la IA para ver su justificación.")
            return
        self.vista.dialogo_justificacion.actualizar_datos(self.modelo.justificacion)
        self.vista.dialogo_justificacion.exec()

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
    def gestionar_pdfs(self):
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)
        self.vista.dialogo_pdfs.exec()

    def anadir_pdf(self):
        rutas, _ = QFileDialog.getOpenFileNames(self.vista, "Seleccionar PDFs", "", "Archivos PDF (*.pdf)")
        for ruta in rutas:
            nombre = os.path.basename(ruta)
            tamano = os.path.getsize(ruta)
            self.modelo.anadir_pdf(ruta, nombre, tamano)
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)

    def eliminar_pdf(self):
        filas_seleccionadas = set(item.row() for item in self.vista.dialogo_pdfs.tabla.selectedItems())
        for fila in sorted(filas_seleccionadas, reverse=True):
            del self.modelo.pdfs_locales[fila]
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)

    def vaciar_pdfs(self):
        self.modelo.vaciar_pdfs()
        self.vista.dialogo_pdfs.actualizar_datos(self.modelo.pdfs_locales)
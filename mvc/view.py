from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QCheckBox, QLabel, QComboBox, QSpinBox, 
                             QPushButton, QGroupBox, QRadioButton, QDialog, 
                             QTableWidget, QTableWidgetItem, QTextEdit, 
                             QHeaderView, QFileDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap # Importar QPixmap para manejar imágenes

# =====================================================================
# VENTANAS SECUNDARIAS (QDialogs)
# =====================================================================

class VentanaHipotesis(QDialog):
    """Ventana 2: Muestra la lista o ranking de hipótesis."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hipótesis Posibles")
        self.resize(500, 300)
        layout = QVBoxLayout(self)

        self.tabla = QTableWidget(0, 3)
        self.tabla.setHorizontalHeaderLabels(["Hipótesis", "Probabilidad", "Estado"])
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabla)

        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.clicked.connect(self.accept)
        layout.addWidget(btn_cerrar)

    def actualizar_datos(self, hipotesis_lista):
        self.tabla.setRowCount(0)
        for row, hip in enumerate(hipotesis_lista):
            self.tabla.insertRow(row)
            self.tabla.setItem(row, 0, QTableWidgetItem(str(hip.get("nombre", ""))))
            self.tabla.setItem(row, 1, QTableWidgetItem(str(hip.get("probabilidad", ""))))
            self.tabla.setItem(row, 2, QTableWidgetItem(str(hip.get("estado", ""))))

class VentanaDiagnostico(QDialog):
    """Ventana 3: Presenta el diagnóstico final y el nivel de confianza."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Diagnóstico Final (Generado por Ollama)") # Reflejo de IA
        self.resize(400, 200)
        layout = QVBoxLayout(self)

        self.lbl_diagnostico = QLabel("<b>Diagnóstico:</b> ")
        self.lbl_diagnostico.setWordWrap(True)
        self.lbl_confianza = QLabel("<b>Nivel de confianza:</b> ")
        
        layout.addWidget(self.lbl_diagnostico)
        layout.addWidget(self.lbl_confianza)

        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.clicked.connect(self.accept)
        layout.addWidget(btn_cerrar)

    def actualizar_datos(self, diagnostico, confianza):
        self.lbl_diagnostico.setText(f"<b>Diagnóstico:</b> {diagnostico}")
        self.lbl_confianza.setText(f"<b>Nivel de confianza:</b> {confianza}")

class VentanaJustificacion(QDialog):
    """Ventana 4: Explica el razonamiento detrás del diagnóstico."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Justificación de la IA (Ollama)") # Reflejo de IA
        self.resize(600, 400)
        layout = QVBoxLayout(self)

        self.texto_justificacion = QTextEdit()
        self.texto_justificacion.setReadOnly(True) 
        layout.addWidget(self.texto_justificacion)

        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.clicked.connect(self.accept)
        layout.addWidget(btn_cerrar)

    def actualizar_datos(self, justificacion_texto):
        self.texto_justificacion.setText(justificacion_texto)

class VentanaPDFs(QDialog):
    """Ventana 5: Gestión del conocimiento local aportado por el usuario."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Gestión de PDFs")
        self.resize(500, 300)
        layout = QVBoxLayout(self)

        self.tabla = QTableWidget(0, 3)
        self.tabla.setHorizontalHeaderLabels(["Nombre", "Ruta", "Tamaño"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabla)

        # Botones de gestión
        btn_layout = QHBoxLayout()
        self.btn_anadir = QPushButton("Añadir PDFs")
        self.btn_eliminar = QPushButton("Eliminar Seleccionados")
        self.btn_vaciar = QPushButton("Vaciar Lista")
        
        btn_layout.addWidget(self.btn_anadir)
        btn_layout.addWidget(self.btn_eliminar)
        btn_layout.addWidget(self.btn_vaciar)
        layout.addLayout(btn_layout)

    def actualizar_datos(self, lista_pdfs):
        """Muestra los metadatos básicos de los PDFs."""
        self.tabla.setRowCount(0)
        for row, pdf in enumerate(lista_pdfs):
            self.tabla.insertRow(row)
            self.tabla.setItem(row, 0, QTableWidgetItem(str(pdf.get("nombre", ""))))
            self.tabla.setItem(row, 1, QTableWidgetItem(str(pdf.get("ruta", ""))))
            self.tabla.setItem(row, 2, QTableWidgetItem(f"{pdf.get('tamano', 0)} bytes"))

class VentanaWeb(QDialog):
    """Ventana 6: Muestra las fuentes de internet consultadas."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Fuentes Web Utilizadas")
        self.resize(600, 300)
        layout = QVBoxLayout(self)

        self.tabla = QTableWidget(0, 3)
        self.tabla.setHorizontalHeaderLabels(["Título", "URL", "Fecha"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tabla)

        btn_cerrar = QPushButton("Cerrar")
        btn_cerrar.clicked.connect(self.accept)
        layout.addWidget(btn_cerrar)

    def actualizar_datos(self, lista_fuentes):
        """Presenta las fuentes de forma ordenada."""
        self.tabla.setRowCount(0)
        for row, fuente in enumerate(lista_fuentes):
            self.tabla.insertRow(row)
            self.tabla.setItem(row, 0, QTableWidgetItem(str(fuente.get("titulo", ""))))
            self.tabla.setItem(row, 1, QTableWidgetItem(str(fuente.get("url", ""))))
            self.tabla.setItem(row, 2, QTableWidgetItem(str(fuente.get("fecha", ""))))


# =====================================================================
# VENTANA PRINCIPAL (QMainWindow)
# =====================================================================

class VistaPrincipal(QMainWindow):
    """Ventana 1: Entrada de síntomas y observables."""
    def __init__(self, modelo):
        super().__init__()
        self.modelo = modelo
        self.initUI()

        # Instanciamos los diálogos secundarios
        self.dialogo_hipotesis = VentanaHipotesis(self)
        self.dialogo_diagnostico = VentanaDiagnostico(self)
        self.dialogo_justificacion = VentanaJustificacion(self)
        self.dialogo_pdfs = VentanaPDFs(self)
        self.dialogo_web = VentanaWeb(self)

    def initUI(self):
        self.setWindowTitle("Herramienta de diagnóstico de rendimiento")
        self.setGeometry(100, 100, 750, 650)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- HEADER CON LOGO (NUEVO) ---
        header_layout = QHBoxLayout()
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter) # Centrar el header
        
        # Cargar y configurar el logo de Ollama
        logo_label = QLabel()
        pixmap = QPixmap("resources/ollama-icon.png")
        # Escalar a una altura decorativa de 50 píxeles, manteniendo la proporción y suavizado
        scaled_pixmap = pixmap.scaledToHeight(50, Qt.TransformationMode.SmoothTransformation) 
        logo_label.setPixmap(scaled_pixmap)
        header_layout.addWidget(logo_label)
        
        # Opcional: añadir un título decorativo junto al logo para que quede más integrado
        title_decorativo = QLabel("¿Por donde empezamos?")
        title_decorativo.setStyleSheet("font-size: 20px; font-weight: bold; color: #3730A3; margin-left: 10px;")
        header_layout.addWidget(title_decorativo)
        
        main_layout.addLayout(header_layout) # Añadir el header al principio

        # --- 1. SECCIÓN DE SÍNTOMAS --- 
        sintomas_group = QGroupBox("Entrada de Síntomas")
        sintomas_layout = QVBoxLayout()
        self.checkboxes_sintomas = {}
        
        for sintoma in self.modelo.sintomas_disponibles:
            cb = QCheckBox(sintoma["descripcion"])
            self.checkboxes_sintomas[sintoma["id"]] = cb
            sintomas_layout.addWidget(cb)
            
        sintomas_group.setLayout(sintomas_layout)
        main_layout.addWidget(sintomas_group)

        # --- 2. SECCIÓN DE OBSERVABLES --- 
        obs_group = QGroupBox("Observables")
        obs_layout = QVBoxLayout()
        self.inputs_observables = {}
        
        for obs in self.modelo.obs_categoricos_disponibles:
            h_layout = QHBoxLayout()
            h_layout.addWidget(QLabel(obs["etiqueta"] + ":"))
            combo = QComboBox()
            combo.addItems(obs["valores"])
            self.inputs_observables[obs["id"]] = combo
            h_layout.addWidget(combo)
            obs_layout.addLayout(h_layout)
            
        for obs in self.modelo.obs_cuantitativos_disponibles:
            h_layout = QHBoxLayout()
            h_layout.addWidget(QLabel(obs["etiqueta"] + ":"))
            spin = QSpinBox()
            spin.setRange(obs["rango"][0], obs["rango"][1])
            self.inputs_observables[obs["id"]] = spin
            h_layout.addWidget(spin)
            obs_layout.addLayout(h_layout)
            
        obs_group.setLayout(obs_layout)
        main_layout.addWidget(obs_group)

        # --- 3. SELECTOR DE MODO --- 
        modo_group = QGroupBox("Selector de Modo de Conocimiento")
        modo_layout = QHBoxLayout()
        self.btn_local = QRadioButton("Modo Local (Sólo PDFs)") 
        self.btn_web = QRadioButton("Modo Web (Internet + PDFs)")
        self.btn_local.setChecked(True) 
        
        modo_layout.addWidget(self.btn_local)
        modo_layout.addWidget(self.btn_web)
        modo_group.setLayout(modo_layout)
        main_layout.addWidget(modo_group)

        # --- 4. CONTROLES DE ACCIÓN --- 
        btn_layout = QHBoxLayout()
        self.btn_evaluar = QPushButton("Evaluar Hipótesis") 
        
        # Botón actualizado para reflejar el uso de la IA
        self.btn_diagnosticar = QPushButton("Diagnosticar con IA (Ollama)") 
        
        self.btn_justificacion = QPushButton("Ver Justificación")
        self.btn_pdfs = QPushButton("Gestión de PDFs") 
        self.btn_web_sources = QPushButton("Fuentes Web")
        
        btn_layout.addWidget(self.btn_evaluar)
        btn_layout.addWidget(self.btn_diagnosticar)
        btn_layout.addWidget(self.btn_justificacion)
        btn_layout.addWidget(self.btn_pdfs)
        btn_layout.addWidget(self.btn_web_sources)
        
        main_layout.addLayout(btn_layout)

        # --- 5. BARRA DE ESTADO ---
        # Refleja desde el inicio que el motor de IA está listo
        self.lbl_estado = QLabel("Estado: Motor IA (Ollama) conectado y listo.")
        self.lbl_estado.setStyleSheet("color: gray; font-style: italic;")
        self.lbl_estado.setAlignment(Qt.AlignmentFlag.AlignRight)
        main_layout.addWidget(self.lbl_estado)

    def obtener_datos_interfaz(self):
        """Lee el estado actual de la interfaz para pasarlo al controlador."""
        sintomas_seleccionados = [sid for sid, cb in self.checkboxes_sintomas.items() if cb.isChecked()]
        
        observables = {}
        for oid, widget in self.inputs_observables.items():
            if isinstance(widget, QComboBox):
                observables[oid] = widget.currentText()
            elif isinstance(widget, QSpinBox):
                observables[oid] = widget.value()
                
        modo = "Local" if self.btn_local.isChecked() else "Web"
        
        return sintomas_seleccionados, observables, modo
# Diagnóstico de Configuración de Videojuegos (Optimización de FPS)

Sistema Basado en el Conocimiento (SBC) con interfaz de escritorio en **PyQt6**, arquitectura **Modelo-Vista-Controlador (MVC)** e inferencia local (**Edge AI**) mediante **Ollama** y **Llama 3**.

Proyecto desarrollado para la asignatura **Ingeniería de Sistemas Software Basados en Conocimiento (ISSBC)** de la Escuela Politécnica Superior de Córdoba (EPSC) — Universidad de Córdoba.

---

## Descripción general

En el entorno del *PC Gaming*, la enorme diversidad de combinaciones de hardware (CPU, GPU, RAM y almacenamiento) y parámetros gráficos dificulta que un usuario identifique con precisión el origen de un rendimiento deficiente. Esta aplicación actúa como un **consultor técnico virtual** que analiza los síntomas observados y las métricas del equipo para aislar el cuello de botella real y proponer ajustes de configuración o mejoras de hardware acompañadas de una justificación técnica.

El sistema adopta un **enfoque híbrido simbólico-conexionista**:

- **Componente simbólica**: externaliza la ontología del dominio (síntomas y observables con sus tipos y rangos) en [`config_dominio.json`](config_dominio.json) y estructura el software mediante el patrón **MVC**, siguiendo el principio de **Diseño con Conservación de la Estructura**.
- **Componente conexionista**: delega el razonamiento en el modelo **Llama 3** ejecutado localmente a través de **Ollama**, aportando razonamiento por analogía y amplio conocimiento sobre hardware y videojuegos sin las limitaciones de mantenimiento de una base de reglas rígida.

---

## Fundamento de Ingeniería del Conocimiento

El problema se modela según la taxonomía de **CommonKADS** como una **Tarea Analítica de Diagnóstico**, cuyo objetivo es determinar la causa raíz de la desviación entre el rendimiento esperado y el observado en un sistema técnico existente (`PC Gaming`).

Siguiendo la distinción de **Allen Newell** entre *Nivel de Conocimiento* y *Nivel Simbólico*, el conocimiento del sistema se organiza en tres niveles:

1. **Conocimiento del dominio**: representado de forma declarativa en [`config_dominio.json`](config_dominio.json) mediante esquemas de síntomas y observables (categóricos y cuantitativos).
2. **Conocimiento de las inferencias**: materializado en el motor de inferencia local (**Llama 3** sobre **Ollama**). El modelo traduce las selecciones técnicas del usuario en un *prompt* estructurado y acotado al dominio para reducir el no-determinismo y evitar respuestas fuera de contexto.
3. **Conocimiento de la tarea**: orientado a producir un diagnóstico final, un nivel de confianza (`Alto` / `Medio` / `Bajo`) y una justificación detallada del razonamiento.

### Ventajas del despliegue local (*Edge AI*)

- **Privacidad y soberanía del dato**: toda la inferencia se realiza en el equipo local sin enviar información a servidores externos.
- **Independencia de red**: capacidad de operar en entornos aislados (*air-gapped*) sin depender de APIs en la nube ni sufrir latencias o costes asociados.
- **Eficiencia en hardware doméstico**: uso de Llama 3 (8B) con cuantización asimétrica de pesos a 4 bits (`Q4_K_M`), reduciendo la huella en memoria a ~4,8 GB frente a más de 16 GB en precisión FP16.

---

## Dominio modelado (`config_dominio.json`)

La aplicación está parametrizada para la entidad **`PC Gaming`** dentro del dominio **`Diagnóstico de Configuración de Videojuegos (Optimización de FPS)`**.

### Síntomas disponibles

| ID | Descripción |
| :--- | :--- |
| `s1` | Bajos FPS constantes (bajo el umbral deseado) |
| `s2` | Stuttering (tirones o micro-cortes) |
| `s3` | Caídas drásticas de FPS en zonas concurridas |
| `s4` | Texturas que tardan en cargar (Popping) |
| `s5` | El juego se cierra inesperadamente (Crash a escritorio) |

### Observables categóricos

| ID | Observable | Valores posibles |
| :--- | :--- | :--- |
| `oc1` | Resolución de juego | `1080p`, `1440p`, `4K`, `Otra` |
| `oc2` | Calidad Gráfica General | `Baja`, `Media`, `Alta`, `Ultra` |
| `oc3` | Ray Tracing | `Desactivado`, `Activado (Bajo)`, `Activado (Alto)` |
| `oc4` | Tecnología de Escalado | `Ninguna`, `DLSS`, `FSR`, `XeSS` |
| `oc5` | Tipo de almacenamiento principal | `SSD NVMe M.2`, `SSD SATA`, `HDD (Disco mecánico)` |

### Observables cuantitativos

| ID | Observable | Tipo | Rango |
| :--- | :--- | :--- | :--- |
| `oq1` | Temperatura media GPU (°C) | Entero | `30` – `110` |
| `oq2` | Temperatura media CPU (°C) | Entero | `30` – `110` |
| `oq3` | Memoria RAM del sistema (GB) | Entero | `4` – `128` |

> **Reconfigurabilidad y escalabilidad**: el Modelo actúa como una carcasa (*shell*) independiente del dominio y la Vista genera los controles dinámicamente a partir del JSON. Es posible añadir nuevos síntomas u observables —o reutilizar la herramienta para otro dominio de diagnóstico— editando únicamente [`config_dominio.json`](config_dominio.json), sin modificar código en la Vista ni en el Controlador.

---

## Arquitectura del sistema

El proyecto implementa una arquitectura **MVC estricta** con ejecución concurrente para la inferencia del LLM:

```mermaid
flowchart LR
    JSON["config_dominio.json (Dominio)"] --> Model
    subgraph MVC ["Aplicación de escritorio (Python + PyQt6)"]
        View["Vista (mvc/view.py)"] <-->|"Señales y Slots"| Controller["Controlador (mvc/controller.py)"]
        Controller <-->|"Estado y resultados"| Model["Modelo (mvc/model.py)"]
        Controller -->|"Lanza hilo secundario"| Worker["TrabajadorIA (QThread)"]
        Worker -->|"ejecutar_diagnostico_ia()"| Model
    end
    Model <-->|"API REST local (:11434)"| Ollama["Ollama — Llama 3 (8B Q4_K_M)"]
```

### Estructura del repositorio

```text
diagnostico-ollama/
├── main.py                 # Punto de entrada, QApplication, estilos QSS globales e inyección MVC
├── config_dominio.json     # Base de conocimiento declarativa (síntomas y observables)
├── mvc/
│   ├── model.py            # ModeloDiagnostico: estado, carga de JSON e integración con Ollama
│   ├── view.py             # VistaPrincipal y ventanas secundarias (QDialogs) en PyQt6
│   └── controller.py       # ControladorDiagnostico y TrabajadorIA (QThread)
├── resources/
│   ├── ollama-icon.png     # Logotipo mostrado en la cabecera de la ventana principal
│   ├── uparrow.png         # Icono personalizado para QSpinBox
│   └── downarrow.png       # Icono personalizado para QComboBox y QSpinBox
└── README.md
```

### Detalle de los componentes

- **Orquestador ([`main.py`](main.py))**: instancia `QApplication`, aplica una hoja de estilos global (**QSS**) mediante `aplicar_estilo_moderno(app)` (tarjetas redondeadas, paleta índigo, controles con iconos propios y barra de progreso estilizada), ensambla las dependencias MVC (`ModeloDiagnostico` → `VistaPrincipal` → `ControladorDiagnostico`) y lanza el bucle de eventos de Qt.
- **Modelo ([`mvc/model.py`](mvc/model.py))**:
  - Carga dinámicamente `config_dominio.json` en `cargar_configuracion()` con manejo seguro de errores (`FileNotFoundError`, `JSONDecodeError`).
  - Gestiona las selecciones del usuario, el modo de conocimiento (`Local` / `Web`), los metadatos de PDFs locales, las fuentes web, las hipótesis y los resultados del diagnóstico.
  - En `ejecutar_diagnostico_ia()`, traduce los IDs a descripciones legibles, construye un *prompt* técnico adaptado al modo seleccionado y consulta localmente a `ollama.generate(model="llama3", prompt=prompt)`.
  - Implementa **degradación elegante** encapsulando la comunicación con Ollama en bloques `try-except` para informar al usuario si el servidor local no está disponible sin cerrar la aplicación.
- **Vista ([`mvc/view.py`](mvc/view.py))**:
  - **Interfaz basada en datos (*Data-Driven UI*)**: crea dinámicamente `QCheckBox` para cada síntoma, `QComboBox` para observables categóricos y `QSpinBox` con validación de rango para observables cuantitativos.
  - Incluye cabecera con el icono de Ollama, barra de estado inferior y barra de progreso indeterminada (`QProgressBar`) visible durante el análisis.
  - Gestiona cinco diálogos secundarios (`QDialog`):
    - `VentanaHipotesis`: tabla con columnas *Hipótesis*, *Probabilidad* y *Estado*.
    - `VentanaDiagnostico`: muestra el resumen del diagnóstico, el nivel de confianza y el botón destacado **"Leer Justificación Detallada"** para pasar directamente al análisis completo.
    - `VentanaJustificacion`: visor de solo lectura (`QTextEdit`) con el diagnóstico y razonamiento completo generado por Llama 3.
    - `VentanaPDFs`: gestor de documentos PDF locales (*Añadir PDFs*, *Eliminar Seleccionados*, *Vaciar Lista*), mostrando nombre, ruta y tamaño en bytes.
    - `VentanaWeb`: tabla (`QTableWidget`) de fuentes web utilizadas (*Título*, *URL*, *Fecha*).
- **Controlador ([`mvc/controller.py`](mvc/controller.py))**:
  - Conecta los eventos de la Vista con el Modelo mediante el patrón **Señales y Slots**, evitando cualquier comunicación directa entre ambos.
  - **Concurrencia multihilo (`TrabajadorIA`)**: hereda de `QThread` para ejecutar la inferencia de Ollama en segundo plano y evitar el bloqueo del bucle de eventos (*Event Loop Starvation*). Al finalizar, emite la señal `terminado(bool, str)` para actualizar la interfaz.
  - **Validación y retroalimentación visual**: exige al menos un síntoma seleccionado antes de consultar a la IA, muestra un aviso si se utiliza el Modo Local sin PDFs, deshabilita los botones de análisis durante el proceso, activa la barra de progreso y el cursor de espera (`WaitCursor`), y notifica posibles fallos de conexión mediante `QMessageBox.critical`.

---

## Modos de conocimiento y flujo en la interfaz

La ventana principal incluye un selector excluyente (`QRadioButton`) que adapta las instrucciones contextuales enviadas al modelo y el comportamiento de la interfaz:

- **Modo Local (Sólo PDFs)**:
  - Permite adjuntar manuales o guías técnicas desde el botón **"Gestión de PDFs"**. Cuando existen documentos registrados, el *prompt* indica a Llama 3 que priorice dicha información.
  - Si no se ha añadido ningún PDF, la aplicación muestra un aviso informativo (`"Diagnóstico sin PDFs"`) e indica al modelo que base el diagnóstico exclusivamente en su conocimiento general sobre hardware y videojuegos.
  - Al pulsar **"Fuentes Web"** en este modo, se notifica mediante un diálogo que no se han consultado recursos de internet.
- **Modo Web (Internet + PDFs)**:
  - Ajusta el *prompt* para indicar al modelo que complemente los recursos locales teniendo en cuenta novedades, foros y guías técnicas de hardware.
  - Habilita la consulta de la tabla de **"Fuentes Web"** (`VentanaWeb`) con el título, la URL y la fecha de las referencias registradas.

Tras pulsar **"Diagnosticar con IA (Ollama)"**, la inferencia se ejecuta en segundo plano con animación de carga; al terminar, se abre `VentanaDiagnostico` con acceso directo mediante **"Leer Justificación Detallada"** a la respuesta completa en `VentanaJustificacion`.

---

## Ejemplos de diagnóstico

A continuación se resumen dos escenarios de prueba verificados con el sistema:

| Escenario | Síntomas seleccionados | Observables introducidos | Modo | Resultado del diagnóstico |
| :--- | :--- | :--- | :--- | :--- |
| **1. *Thermal throttling* de CPU con Ray Tracing activo** | Bajos FPS constantes, Stuttering, Popping de texturas | `1080p`, Calidad `Alta`, Ray Tracing `Activado (Alto)`, `DLSS`, `SSD NVMe M.2`, GPU `70 °C`, CPU `90 °C`, RAM `16 GB` | Local | Descarta falta de potencia gráfica, RAM y almacenamiento; aísla el sobrecalentamiento de la CPU (`90 °C`) combinado con Ray Tracing alto y recomienda reducir/desactivar Ray Tracing y mejorar la refrigeración. |
| **2. Inestabilidad del sistema y almacenamiento SATA** | Caídas drásticas de FPS en zonas concurridas, Crash a escritorio | `1080p`, Calidad `Alta`, Ray Tracing `Activado (Bajo)`, `DLSS`, `SSD SATA`, GPU `60 °C`, CPU `90 °C`, RAM `16 GB` | Web | Diferencia una inestabilidad estructural de una sobrecarga gráfica puntual: señala el calor residual de la CPU (`90 °C`) como causa de bloqueos/*crashes* junto con las latencias de carga del `SSD SATA` en zonas densas de *assets*. |

---

## Plataforma tecnológica y requisitos

### Requisitos de software

- **Python 3.10+** (probado en Python 3.12+)
- **PyQt6** (interfaz gráfica, `QThread`, *Signals & Slots*, QSS)
- **[Ollama](https://ollama.com/)** (servidor local de LLMs basado en `llama.cpp` en el puerto `11434`)
- Librería de Python **`ollama`**
- Modelo **`llama3`** (8B, cuantización `Q4_K_M`)

### Requisitos de hardware recomendados

- **CPU**: procesador moderno con soporte de instrucciones SIMD (`AVX2` o `AVX-512`) para ejecución por CPU (*fallback*).
- **Memoria RAM**: mínimo **8 GB** (recomendado **16 GB**).
- **GPU (opcional, recomendada)**: tarjeta gráfica dedicada compatible con **CUDA** o **ROCm** para delegación de capas (*layer offloading*) a VRAM y tasas de generación superiores a 20 tokens/s.

---

## Instalación y ejecución

1. **Clonar el repositorio**:
   ```bash
   git clone https://github.com/i22sagus/diagnostico-ollama.git
   cd diagnostico-ollama
   ```

2. **Instalar Ollama y descargar el modelo Llama 3**:
   - Instala [Ollama](https://ollama.com/) para tu sistema operativo (Windows, Linux o macOS).
   - Descarga el modelo y asegúrate de que el servidor local de Ollama está en ejecución:
     ```bash
     ollama pull llama3
     ```
     *(También puedes probarlo directamente con `ollama run llama3`.)*

3. **Instalar las dependencias de Python** (se recomienda usar un entorno virtual):
   ```bash
   pip install PyQt6 ollama
   ```

4. **Ejecutar la aplicación** desde el directorio raíz del proyecto (donde se encuentran `main.py`, `config_dominio.json` y `resources/`):
   ```bash
   python main.py
   ```
   *(En sistemas donde `python` apunte a otra versión, utiliza `python3 main.py`.)*

---

## Autores y contribuyentes

Este proyecto ha sido realizado conjuntamente por:

- **Sergio Sampedro Guerrero** ([@i22sagus](https://github.com/i22sagus))
- **José Trujillo Medina** ([@trujmedj](https://github.com/trujmedj))
- **Jorge González Vidal** ([@i82govij](https://github.com/i82govij))

# Práctica ISSBC: Interfaz MVC para Sistema de Diagnóstico con LLM

## 1. Dominio elegido y breve descripción

**Dominio:** Diagnóstico de Configuración de Videojuegos (Optimización de FPS)

**Descripción:** Esta aplicación asiste a los usuarios en la identificación de problemas de rendimiento en sus ordenadores al ejecutar videojuegos. A través de la selección de síntomas (stuttering, bajos FPS, crashes) y la introducción de observables técnicos (temperaturas de CPU/GPU, cantidad de RAM, resoluciones), el sistema genera un diagnóstico automatizado. Como característica adicional de diseño, las vistas se generan de forma dinámica a partir de un archivo de configuración (`config_dominio.json`), permitiendo adaptar el dominio sin modificar el código fuente de la interfaz.

## 2. Instrucciones de ejecución

Para ejecutar la aplicación correctamente, sigue estos pasos:

1. Asegúrate de tener Python 3.x instalado en tu sistema.
2. Instala la dependencia gráfica PyQt6 ejecutando en tu terminal:
   `pip install PyQt6`
3. Sitúate en el directorio raíz del proyecto (donde se encuentra `main.py` y `config_dominio.json`).
4. Ejecuta el programa principal con el comando:
   `python main.py`

## 3. Descripción de la arquitectura MVC usada

El proyecto cumple estrictamente con el patrón arquitectónico Modelo-Vista-Controlador (MVC) para separar las responsabilidades:

- **Modelo (`mvc/model.py`):** Mantiene el estado de la aplicación. Es el encargado de leer el archivo JSON para conocer los síntomas y observables disponibles. Además, almacena las selecciones del usuario, la lista de PDFs aportados y los resultados devueltos por el sistema de inferencia (LLM), sin interactuar en absoluto con la interfaz gráfica.
- **Vista (`mvc/view.py`):** Construida con PyQt6. Solo se encarga de dibujar la interfaz (generando componentes dinámicamente según dicte el modelo) y capturar las interacciones del usuario. No contiene lógica de negocio ni toma decisiones. Contiene la ventana principal y todos los diálogos requeridos (Hipótesis, Diagnóstico, Justificación, Gestión de PDFs y Fuentes Web).
- **Controlador (`mvc/controller.py`):** Es el coordinador central. Conecta las señales de los botones de la vista con funciones lógicas. Lee la entrada de la vista, actualiza el modelo e invoca al "LLM" (implementado actualmente como un _stub_ dinámico basado en reglas, preparado para futuras llamadas a la API de Ollama). Finalmente, ordena a la vista qué ventanas emergentes debe mostrar con los resultados.

## 4. Explicación del modo Local/Web y su reflejo en la UI

El sistema permite al usuario elegir qué fuentes de conocimiento debe utilizar el LLM para generar su diagnóstico y justificación:

- **Modo Local:** Restringe el contexto de búsqueda estrictamente a los documentos PDF proporcionados por el usuario y los síntomas introducidos.
- **Modo Web:** Permite al LLM buscar información adicional y fiable en internet (foros, guías de hardware) para enriquecer el diagnóstico, además de los PDFs locales.

**Reflejo en la UI:**
Esta selección se refleja en la interfaz principal mediante un `QGroupBox` con opciones excluyentes (`QRadioButton`) de "Modo Local" y "Modo Web". Cuando se genera un diagnóstico, la ventana de **Justificación** refleja qué fuentes se han empleado. Además, la interfaz incluye un botón dedicado a **"Fuentes Web"**; si se hace clic en él estando en Modo Local, el sistema informa mediante una alerta de que no se ha utilizado internet. Si se está en Modo Web, despliega una tabla (`QTableWidget`) con el título, URL y fecha de acceso de las páginas consultadas por el LLM, garantizando así la trazabilidad del diagnóstico.

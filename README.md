# DraftPulse — Plataforma de Gestion y Analitica Fantasy Futbolistica (NoSQL)

Sistema integrado de gestion de ligas Fantasy y analitica deportiva inspirado en **Sofascore Fantasy**, construido sobre **MongoDB** y **Python (PyMongo, Streamlit, pandas y Plotly)**.

El sistema administra un catalogo polimorfico de 70 futbolistas internacionales y 10 clubes bajo formacion tactica `1-2-2-2` con tope presupuestario, permitiendo ejecutar transferencias en tiempo real, asignar capitanes (puntos x2), simular jornadas y reconstruir la tabla general acumulada mediante pipelines de agregacion NoSQL y control de acceso por roles (RBAC).

---

## Arquitectura y estructura del repositorio

```text
DraftPulse_Fantasy_BDA/
├── .streamlit/
│   └── config.toml                          # Tema oscuro azul Sofascore para la interfaz Streamlit
├── data/
│   └── futbolistas_fantasy.csv              # Dataset base de referencia del catalogo de jugadores
├── doc/
│   └── Documentacion_Tecnica_DraftPulse.pdf # Documento tecnico final, diagramas y diccionario de datos
├── scripts/
│   ├── cargar_datos.py                      # Carga semilla: 70 futbolistas, 10 equipos, usuarios RBAC e indices
│   └── consultas_agregacion.js              # Pipelines nativos en mongosh y verificacion de indices con explain()
├── src/
│   ├── app.py                               # Aplicacion web Streamlit: cancha tactica, mercado y graficas Plotly
│   └── database.py                          # Capa de acceso a datos PyMongo: CRUD, agregaciones y auditoria
├── .env.example                             # Plantilla de variables de entorno (URI, BD y credenciales)
├── .gitignore                               # Exclusiones de entornos virtuales, cache y archivos temporales
├── README.md                                # Documentacion principal y guia de despliegue del repositorio
└── requirements.txt                         # Dependencias exactas de Python


Requisitos previosMongoDB Community Server 7/8 en ejecución local (mongodb://localhost:27017/).Python 3.10+ (entorno virtual recomendado).MongoDB Shell (mongosh) o MongoDB Compass (opcional, para consultas nativas e inspección visual).Instalación y configuración1. Clonar el repositorio y configurar variables de entornoBashgit clone [https://github.com/landac2-ui/draftpulse-nosq.git](https://github.com/landac2-ui/draftpulse-nosq.git)
cd draftpulse-nosq
copy .env.example .env        # En Windows CMD / PowerShell (en Linux/Mac: cp .env.example .env)
2. Preparar entorno virtual de Python e instalar dependenciasBashpy -m venv .venv
.\.venv\Scripts\Activate.ps1  # En Windows PowerShell (en Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
3. Inicializar MongoDB (colecciones, datos base e índices)El script scripts/cargar_datos.py limpia colecciones previas, inserta los documentos semilla en draftpulse_bd y crea los índices de rendimiento:futbolistas (70 documentos): esquema polimórfico según posición (POR con atajadas vs. DEF, MED, DEL con goles y asistencias), clave única jugador_id e índice compuesto (posicion: 1, puntos_totales: -1).equipos_fantasy (10 clubes iniciales): referencias por jugador_id en capitan_id y plantilla, combinadas con documentos embebidos en historial_jornadas (3 jornadas iniciales).usuarios y auditoria_logs: perfiles RBAC y bitácora persistente de movimientos.Bashpy scripts/cargar_datos.py
EjecuciónPlataforma analítica y CRUD (Streamlit)Bashpy -m streamlit run src/app.py
Credenciales configuradas por defecto (ver .env.example):UsuarioContraseñaRol en draftpulse_bdAcceso en la interfazadmin123adminCRUD completo de futbolistas, cierre/simulación de jornadas, bonos masivos y bitácora de auditoría.carlos123managerGestión de su club asignado (EQ-01), fichajes validando presupuesto/posición y asignación de capitán.scout123scoutSolo consulta y analítica de mercado, eficiencia Pts/M y tabla general acumulada.(También es posible registrar nuevos Directores Técnicos directamente desde la pestaña Registrarse en la pantalla inicial).Consultas nativas en mongosh y verificación de índicesBashmongosh < scripts/consultas_agregacion.js
Evidencias y pruebas claveSeguridad RBAC y Auditoría: validación de permisos en frontend y backend, bloqueando operaciones de escritura al perfil scout y registrando cada movimiento crítico en auditoria_logs.Integridad documental y reglas de negocio: validación de claves únicas (jugador_id, equipo_id, usuario), restricción de transferencias por posición y saldo disponible, y cálculo automático de capitán x2.Rendimiento (explain): uso verificado de IXSCAN sobre el índice compuesto { posicion: 1, puntos_totales: -1 } en consultas filtradas del mercado.Documentación técnica: las capturas comentadas, arquitectura y diccionario de datos completo se encuentran en doc/.
---

*

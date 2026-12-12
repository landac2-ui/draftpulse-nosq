# DraftPulse — Plataforma de Gestión y Analítica Fantasy Futbolística (NoSQL)

Sistema integrado de gestión de ligas Fantasy y analítica deportiva inspirado en **Sofascore Fantasy**, construido sobre **MongoDB** y **Python (PyMongo, Streamlit, pandas y Plotly)**.

El sistema administra un catálogo polimórfico de **70 futbolistas internacionales** y **10 clubes** bajo formación táctica `1-2-2-2` con tope presupuestario, permitiendo ejecutar transferencias en tiempo real, asignar capitanes (puntos x2), simular jornadas y reconstruir la tabla general acumulada mediante pipelines de agregación NoSQL y control de acceso por roles (RBAC).

---

## Arquitectura y estructura del repositorio

```text
draftpulse-nosq/
├── .streamlit/
│   └── config.toml                          # Tema oscuro azul Sofascore para la interfaz Streamlit
├── data/
│   └── futbolistas_fantasy.csv              # Dataset base de referencia del catálogo de jugadores
├── doc/
│   └── Documentacion_Tecnica_DraftPulse.pdf # Documento técnico final, capturas y diccionario de datos
├── scripts/
│   ├── cargar_datos.py                      # Carga semilla: 70 futbolistas, 10 equipos, usuarios RBAC e índices
│   └── consultas_agregacion.js              # Pipelines nativos en mongosh y verificación de índices con explain()
├── src/
│   ├── app.py                               # Aplicación web Streamlit: cancha táctica, mercado y gráficas Plotly
│   └── database.py                          # Capa de acceso a datos PyMongo: CRUD, agregaciones y auditoría
├── .env.example                             # Plantilla de variables de entorno (URI, BD y credenciales)
├── .gitignore                               # Exclusiones de entornos virtuales, caché y archivos temporales
├── README.md                                # Documentación principal y guía de despliegue del repositorio
└── requirements.txt                         # Dependencias exactas de Python
```

---

## Requisitos previos

* **MongoDB Community Server 7/8** en ejecución local (`mongodb://localhost:27017/`).
* **Python 3.10+** (entorno virtual recomendado).
* **MongoDB Shell (`mongosh`)** o **MongoDB Compass** (opcional, para consultas nativas e inspección visual).

---

## Instalación y configuración

### 1. Clonar el repositorio y configurar credenciales

```bash
git clone [https://github.com/landac2-ui/draftpulse-nosq.git](https://github.com/landac2-ui/draftpulse-nosq.git)
cd draftpulse-nosq
copy .env.example .env
```

### 2. Preparar entorno Python e instalar dependencias

```bash
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Inicializar MongoDB (colecciones, datos base e índices)

El script `scripts/cargar_datos.py` limpia colecciones previas, inserta los documentos semilla en `draftpulse_bd` y crea los índices:

1. `futbolistas` (70 documentos): esquema polimórfico según posición (`POR` con `atajadas` vs. `DEF`, `MED`, `DEL` con `goles` y `asistencias`), clave única `jugador_id` e índice compuesto `(posicion: 1, puntos_totales: -1)`.
2. `equipos_fantasy` (10 clubes iniciales): referencias por `jugador_id` en `capitan_id` y `plantilla`, combinadas con documentos embebidos en `historial_jornadas` (3 jornadas iniciales).
3. `usuarios` y `auditoria_logs`: perfiles RBAC y bitácora persistente de movimientos.

```bash
py scripts/cargar_datos.py
```

---

## Ejecución

### Plataforma analítica y CRUD (Streamlit)

```bash
py -m streamlit run src/app.py
```

Credenciales configuradas por defecto (ver `.env.example`):

| Usuario | Contraseña | Rol en `draftpulse_bd` | Acceso en la interfaz |
| :--- | :--- | :--- | :--- |
| `admin` | `123` | `admin` | CRUD completo de futbolistas, cierre/simulación de jornadas, bonos masivos y bitácora de auditoría |
| `carlos` | `123` | `manager` | Gestión de su club asignado (`EQ-01`), fichajes validando presupuesto/posición y asignación de capitán |
| `scout` | `123` | `scout` | Solo consulta y analítica de mercado, eficiencia Pts/M y tabla general acumulada |

### Consultas nativas en `mongosh` y verificación de índices

```bash
mongosh < scripts/consultas_agregacion.js
```

---

## Evidencias y pruebas clave

* **Seguridad RBAC y Auditoría:** validación de permisos en frontend y backend, bloqueando operaciones de escritura al perfil `scout` y registrando cada movimiento crítico en `auditoria_logs`.
* **Integridad documental y reglas de negocio:** validación de claves únicas (`jugador_id`, `equipo_id`, `usuario`), restricción de transferencias por posición y saldo disponible, y cálculo automático de capitán x2.
* **Rendimiento (`explain`):** uso verificado de `IXSCAN` sobre el índice compuesto `{ posicion: 1, puntos_totales: -1 }` en consultas filtradas del mercado.
* **Documentación técnica:** las capturas comentadas, diagramas y diccionario de datos completo se encuentran en `doc/`.




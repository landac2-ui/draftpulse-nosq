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

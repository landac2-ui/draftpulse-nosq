import logging
from datetime import datetime
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.errors import PyMongoError

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

URI = "mongodb://localhost:27017/"
NOMBRE_BD = "draftpulse_bd"


def crear_jugador(jid, nombre, club, pos, precio, pts, activo, goles, asist, atajadas, etiquetas):
    """Construye el documento polimórfico de un futbolista según su posición."""
    return {
        "jugador_id": jid,
        "nombre": nombre,
        "club": club,
        "posicion": pos,
        "precio": float(precio),
        "puntos_totales": int(pts),
        "activo": bool(activo),
        "goles": int(goles),
        "asistencias": int(asist),
        "atajadas": int(atajadas) if pos == "POR" else None,
        "etiquetas": etiquetas,
    }


# = = = = = Catálogo de 70 Futbolistas (Polimorfismo por Posición) = = = = =

FUTBOLISTAS_INICIALES = [
    # --- PORTEROS (10) ---
    crear_jugador("J01", "Thibaut Courtois", "Real Madrid", "POR", 12.5, 42, True, 0, 0, 28, ["Titular", "Muro"]),
    crear_jugador("J02", "Alisson Becker", "Liverpool", "POR", 12.0, 39, True, 0, 1, 25, ["Titular", "Seguro"]),
    crear_jugador("J03", "Gianluigi Donnarumma", "PSG", "POR", 11.5, 36, True, 0, 0, 24, ["Titular"]),
    crear_jugador("J04", "Emiliano Martinez", "Aston Villa", "POR", 10.5, 35, True, 0, 0, 26, ["Titular", "Atajapenales"]),
    crear_jugador("J25", "Jan Oblak", "Atletico Madrid", "POR", 11.0, 34, True, 0, 0, 23, ["Titular"]),
    crear_jugador("J26", "David Raya", "Arsenal", "POR", 10.5, 37, True, 0, 0, 22, ["Titular", "En Racha"]),
    crear_jugador("J27", "Mike Maignan", "AC Milan", "POR", 10.0, 31, True, 0, 0, 21, ["Titular"]),
    crear_jugador("J28", "Unai Simon", "Athletic Club", "POR", 9.5, 29, True, 0, 0, 20, ["Titular"]),
    crear_jugador("J29", "Gregor Kobel", "Borussia Dortmund", "POR", 9.0, 27, True, 0, 0, 19, ["Titular"]),
    crear_jugador("J30", "Marc-Andre ter Stegen", "FC Barcelona", "POR", 11.0, 14, False, 0, 0, 11, ["Lesionado"]),

    # --- DEFENSAS (22) ---
    crear_jugador("J05", "Virgil van Dijk", "Liverpool", "DEF", 13.0, 46, True, 3, 1, None, ["Titular", "Capitán Club", "Estrella"]),
    crear_jugador("J06", "William Saliba", "Arsenal", "DEF", 12.5, 44, True, 2, 1, None, ["Titular", "Solidez"]),
    crear_jugador("J07", "Achraf Hakimi", "PSG", "DEF", 12.0, 41, True, 2, 4, None, ["Titular", "Ofensivo"]),
    crear_jugador("J08", "Antonio Rudiger", "Real Madrid", "DEF", 11.5, 38, True, 2, 0, None, ["Titular"]),
    crear_jugador("J09", "Alejandro Grimaldo", "Bayer Leverkusen", "DEF", 11.5, 45, True, 3, 5, None, ["Titular", "Balón Parado"]),
    crear_jugador("J10", "Joshua Kimmich", "Bayern Munich", "DEF", 12.0, 40, True, 1, 5, None, ["Titular", "Polivalente"]),
    crear_jugador("J11", "Dani Carvajal", "Real Madrid", "DEF", 10.5, 18, False, 1, 2, None, ["Lesionado"]),
    crear_jugador("J12", "Theo Hernandez", "AC Milan", "DEF", 11.0, 36, True, 2, 3, None, ["Titular", "Velocidad"]),
    crear_jugador("J31", "Trent Alexander-Arnold", "Liverpool", "DEF", 12.5, 43, True, 1, 6, None, ["Titular", "Asistidor"]),
    crear_jugador("J32", "Ruben Dias", "Manchester City", "DEF", 11.5, 35, True, 1, 0, None, ["Titular"]),
    crear_jugador("J33", "Josko Gvardiol", "Manchester City", "DEF", 11.0, 39, True, 3, 1, None, ["Titular", "Goleador"]),
    crear_jugador("J34", "Jules Kounde", "FC Barcelona", "DEF", 10.5, 37, True, 1, 3, None, ["Titular"]),
    crear_jugador("J35", "Alessandro Bastoni", "Inter Milan", "DEF", 11.0, 38, True, 1, 4, None, ["Titular"]),
    crear_jugador("J36", "Federico Dimarco", "Inter Milan", "DEF", 11.0, 42, True, 2, 4, None, ["Titular", "En Racha"]),
    crear_jugador("J37", "Gabriel Magalhaes", "Arsenal", "DEF", 11.0, 41, True, 3, 0, None, ["Titular", "Juego Aéreo"]),
    crear_jugador("J38", "Nuno Mendes", "PSG", "DEF", 9.5, 31, True, 1, 2, None, ["Titular"]),
    crear_jugador("J39", "Alphonso Davies", "Bayern Munich", "DEF", 10.0, 33, True, 1, 3, None, ["Titular"]),
    crear_jugador("J40", "Cristian Romero", "Tottenham", "DEF", 9.5, 29, True, 2, 0, None, ["Titular"]),
    crear_jugador("J41", "Pau Cubarsi", "FC Barcelona", "DEF", 8.5, 30, True, 0, 2, None, ["Promesa", "Titular"]),
    crear_jugador("J42", "Ronald Araujo", "FC Barcelona", "DEF", 10.0, 15, False, 0, 0, None, ["Lesionado"]),
    crear_jugador("J43", "Jonathan Tah", "Bayer Leverkusen", "DEF", 9.0, 32, True, 2, 0, None, ["Titular"]),
    crear_jugador("J44", "Pedro Porro", "Tottenham", "DEF", 9.5, 34, True, 1, 4, None, ["Titular", "Ofensivo"]),

    # --- MEDIOCAMPISTAS (20) ---
    crear_jugador("J13", "Jude Bellingham", "Real Madrid", "MED", 15.5, 54, True, 6, 4, None, ["Titular", "Estrella", "MVP"]),
    crear_jugador("J14", "Florian Wirtz", "Bayer Leverkusen", "MED", 14.0, 50, True, 5, 6, None, ["Titular", "Estrella"]),
    crear_jugador("J15", "Federico Valverde", "Real Madrid", "MED", 13.0, 44, True, 3, 4, None, ["Titular", "Todoterreno"]),
    crear_jugador("J16", "Pedri Gonzalez", "FC Barcelona", "MED", 12.5, 41, True, 2, 5, None, ["Titular", "Cerebro"]),
    crear_jugador("J17", "Declan Rice", "Arsenal", "MED", 12.5, 39, True, 2, 3, None, ["Titular"]),
    crear_jugador("J18", "Kevin De Bruyne", "Manchester City", "MED", 14.5, 22, False, 2, 4, None, ["Duda"]),
    crear_jugador("J45", "Cole Palmer", "Chelsea", "MED", 14.5, 53, True, 7, 5, None, ["Titular", "Estrella", "En Racha"]),
    crear_jugador("J46", "Martin Odegaard", "Arsenal", "MED", 13.0, 42, True, 3, 5, None, ["Titular", "Capitán Club"]),
    crear_jugador("J47", "Jamal Musiala", "Bayern Munich", "MED", 14.0, 49, True, 5, 4, None, ["Titular", "Estrella"]),
    crear_jugador("J48", "Rodri Hernandez", "Manchester City", "MED", 13.5, 19, False, 1, 2, None, ["Lesionado"]),
    crear_jugador("J49", "Phil Foden", "Manchester City", "MED", 13.5, 43, True, 4, 3, None, ["Titular"]),
    crear_jugador("J50", "Bruno Fernandes", "Manchester United", "MED", 12.5, 38, True, 3, 4, None, ["Titular", "Balón Parado"]),
    crear_jugador("J51", "Nicolo Barella", "Inter Milan", "MED", 12.0, 40, True, 2, 4, None, ["Titular"]),
    crear_jugador("J52", "Hakan Calhanoglu", "Inter Milan", "MED", 11.5, 39, True, 3, 3, None, ["Titular", "Penales"]),
    crear_jugador("J53", "Vitinha", "PSG", "MED", 11.0, 36, True, 2, 4, None, ["Titular"]),
    crear_jugador("J54", "Alexis Mac Allister", "Liverpool", "MED", 11.5, 37, True, 2, 3, None, ["Titular"]),
    crear_jugador("J55", "Dani Olmo", "FC Barcelona", "MED", 12.0, 41, True, 4, 2, None, ["Titular", "Llegada"]),
    crear_jugador("J56", "Eduardo Camavinga", "Real Madrid", "MED", 10.5, 31, True, 1, 2, None, ["Titular"]),
    crear_jugador("J57", "Granit Xhaka", "Bayer Leverkusen", "MED", 10.5, 35, True, 2, 4, None, ["Titular"]),
    crear_jugador("J58", "Xavi Simons", "RB Leipzig", "MED", 11.5, 38, True, 3, 4, None, ["Titular", "Promesa"]),

    # --- DELANTEROS (18) ---
    crear_jugador("J19", "Kylian Mbappe", "Real Madrid", "DEL", 17.5, 58, True, 8, 3, None, ["Titular", "Estrella", "Goleador"]),
    crear_jugador("J20", "Erling Haaland", "Manchester City", "DEL", 18.0, 61, True, 10, 1, None, ["Titular", "Estrella", "Pichichi"]),
    crear_jugador("J21", "Vinicius Junior", "Real Madrid", "DEL", 16.5, 55, True, 6, 5, None, ["Titular", "Estrella"]),
    crear_jugador("J22", "Julian Alvarez", "Atletico Madrid", "DEL", 13.5, 44, True, 5, 3, None, ["Titular"]),
    crear_jugador("J23", "Rafael Leao", "AC Milan", "DEL", 13.5, 40, True, 4, 4, None, ["Titular", "Desborde"]),
    crear_jugador("J24", "Santiago Gimenez", "Feyenoord", "DEL", 11.0, 36, True, 5, 1, None, ["Titular", "Goleador"]),
    crear_jugador("J59", "Lamine Yamal", "FC Barcelona", "DEL", 15.0, 56, True, 5, 8, None, ["Titular", "Estrella", "Promesa"]),
    crear_jugador("J60", "Mohamed Salah", "Liverpool", "DEL", 17.0, 60, True, 8, 6, None, ["Titular", "Estrella"]),
    crear_jugador("J61", "Harry Kane", "Bayern Munich", "DEL", 16.5, 57, True, 9, 3, None, ["Titular", "Estrella"]),
    crear_jugador("J62", "Bukayo Saka", "Arsenal", "DEL", 15.0, 52, True, 5, 6, None, ["Titular", "Estrella"]),
    crear_jugador("J63", "Robert Lewandowski", "FC Barcelona", "DEL", 14.5, 51, True, 8, 2, None, ["Titular", "Estrella"]),
    crear_jugador("J64", "Lautaro Martinez", "Inter Milan", "DEL", 14.5, 47, True, 6, 2, None, ["Titular", "Estrella"]),
    crear_jugador("J65", "Raphinha", "FC Barcelona", "DEL", 13.5, 49, True, 6, 4, None, ["Titular", "En Racha"]),
    crear_jugador("J66", "Rodrygo Goes", "Real Madrid", "DEL", 13.0, 38, True, 4, 3, None, ["Titular"]),
    crear_jugador("J67", "Antoine Griezmann", "Atletico Madrid", "DEL", 13.5, 45, True, 4, 5, None, ["Titular", "Estrella"]),
    crear_jugador("J68", "Victor Osimhen", "Galatasaray", "DEL", 13.0, 42, True, 6, 1, None, ["Titular", "Goleador"]),
    crear_jugador("J69", "Alexander Isak", "Newcastle", "DEL", 12.5, 41, True, 5, 2, None, ["Titular"]),
    crear_jugador("J70", "Ollie Watkins", "Aston Villa", "DEL", 12.0, 39, True, 4, 3, None, ["Titular"]),
]


# = = = = = 10 Equipos Fantasy (Formación 1-2-2-2 · 3 Jornadas Jugadas) = = = = =

EQUIPOS_INICIALES = [
    {
        "equipo_id": "EQ-01",
        "nombre_equipo": "Galacticos del Puerto",
        "manager": "Carlos Landa",
        "presupuesto": 8.0,
        "capitan_id": "J19",
        "plantilla": ["J01", "J05", "J07", "J13", "J14", "J19", "J20"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 68},
            {"jornada": 2, "puntos": 74},
            {"jornada": 3, "puntos": 62},
        ],
    },
    {
        "equipo_id": "EQ-02",
        "nombre_equipo": "Jarochos FC",
        "manager": "Diego Morales",
        "presupuesto": 12.5,
        "capitan_id": "J21",
        "plantilla": ["J02", "J06", "J09", "J15", "J16", "J21", "J24"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 61},
            {"jornada": 2, "puntos": 69},
            {"jornada": 3, "puntos": 65},
        ],
    },
    {
        "equipo_id": "EQ-03",
        "nombre_equipo": "Atletico Veracruz",
        "manager": "Sofia Ramirez",
        "presupuesto": 12.5,
        "capitan_id": "J59",
        "plantilla": ["J03", "J08", "J11", "J17", "J18", "J22", "J59"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 57},
            {"jornada": 2, "puntos": 64},
            {"jornada": 3, "puntos": 71},
        ],
    },
    {
        "equipo_id": "EQ-04",
        "nombre_equipo": "Real Boca del Rio",
        "manager": "Andres Herrera",
        "presupuesto": 8.0,
        "capitan_id": "J60",
        "plantilla": ["J25", "J10", "J12", "J45", "J46", "J23", "J60"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 64},
            {"jornada": 2, "puntos": 58},
            {"jornada": 3, "puntos": 66},
        ],
    },
    {
        "equipo_id": "EQ-05",
        "nombre_equipo": "Escualos United",
        "manager": "Valeria Castillo",
        "presupuesto": 5.0,
        "capitan_id": "J61",
        "plantilla": ["J26", "J31", "J32", "J47", "J48", "J61", "J62"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 59},
            {"jornada": 2, "puntos": 67},
            {"jornada": 3, "puntos": 60},
        ],
    },
    {
        "equipo_id": "EQ-06",
        "nombre_equipo": "Tiburones Rojos",
        "manager": "Fernando Mendez",
        "presupuesto": 12.5,
        "capitan_id": "J63",
        "plantilla": ["J27", "J33", "J34", "J49", "J50", "J63", "J64"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 55},
            {"jornada": 2, "puntos": 63},
            {"jornada": 3, "puntos": 64},
        ],
    },
    {
        "equipo_id": "EQ-07",
        "nombre_equipo": "Deportivo Mocambo",
        "manager": "Mariana Ortiz",
        "presupuesto": 18.5,
        "capitan_id": "J65",
        "plantilla": ["J28", "J35", "J36", "J51", "J52", "J65", "J66"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 62},
            {"jornada": 2, "puntos": 56},
            {"jornada": 3, "puntos": 68},
        ],
    },
    {
        "equipo_id": "EQ-08",
        "nombre_equipo": "Inter de Alvarado",
        "manager": "Ricardo Navarro",
        "presupuesto": 21.5,
        "capitan_id": "J67",
        "plantilla": ["J29", "J37", "J38", "J53", "J54", "J67", "J68"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 54},
            {"jornada": 2, "puntos": 60},
            {"jornada": 3, "puntos": 59},
        ],
    },
    {
        "equipo_id": "EQ-09",
        "nombre_equipo": "Racing Xalapa",
        "manager": "Camila Dominguez",
        "presupuesto": 22.0,
        "capitan_id": "J55",
        "plantilla": ["J30", "J39", "J40", "J55", "J56", "J69", "J70"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 51},
            {"jornada": 2, "puntos": 58},
            {"jornada": 3, "puntos": 61},
        ],
    },
    {
        "equipo_id": "EQ-10",
        "nombre_equipo": "Sporting Costa Verde",
        "manager": "Javier Pineda",
        "presupuesto": 15.0,
        "capitan_id": "J19",
        "plantilla": ["J04", "J41", "J42", "J57", "J58", "J19", "J21"],
        "historial_jornadas": [
            {"jornada": 1, "puntos": 65},
            {"jornada": 2, "puntos": 62},
            {"jornada": 3, "puntos": 67},
        ],
    },
]


# = = = = = Usuarios y Roles (RBAC: Admin, Manager, Scout) = = = = =

USUARIOS_INICIALES = [
    {"usuario": "admin", "password": "123", "rol": "admin", "nombre": "Administrador Liga"},
    {"usuario": "carlos", "password": "123", "rol": "manager", "nombre": "Carlos Landa", "equipo_id": "EQ-01"},
    {"usuario": "scout", "password": "123", "rol": "scout", "nombre": "Analista Scout"},
    {"usuario": "diego", "password": "123", "rol": "manager", "nombre": "Diego Morales", "equipo_id": "EQ-02"},
    {"usuario": "sofia", "password": "123", "rol": "manager", "nombre": "Sofia Ramirez", "equipo_id": "EQ-03"},
]


# = = = = = Función Principal de Inicialización e Índices = = = = =

def cargar_datos():
    """Reinicia colecciones en MongoDB, inserta datos semilla y crea índices."""
    client = None
    try:
        client = MongoClient(URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client[NOMBRE_BD]

        # Limpiar colecciones previas para evitar duplicados
        db["futbolistas"].drop()
        db["equipos_fantasy"].drop()
        db["usuarios"].drop()
        db["auditoria_logs"].drop()

        # Insertar documentos iniciales (insert_many)
        db["futbolistas"].insert_many(FUTBOLISTAS_INICIALES)
        db["equipos_fantasy"].insert_many(EQUIPOS_INICIALES)
        db["usuarios"].insert_many(USUARIOS_INICIALES)

        # Registro inicial de auditoría
        db["auditoria_logs"].insert_one({
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usuario": "sistema",
            "rol": "admin",
            "accion": "CARGA INICIAL",
            "detalle": "Base inicializada con 70 futbolistas, 10 equipos y 3 jornadas jugadas",
        })

        # Crear índices únicos y de consulta
        db["futbolistas"].create_index([("jugador_id", ASCENDING)], unique=True)
        db["futbolistas"].create_index([("posicion", ASCENDING), ("puntos_totales", DESCENDING)])
        db["equipos_fantasy"].create_index([("equipo_id", ASCENDING)], unique=True)
        db["usuarios"].create_index([("usuario", ASCENDING)], unique=True)

        logging.info(f"Carga exitosa: {len(FUTBOLISTAS_INICIALES)} futbolistas, {len(EQUIPOS_INICIALES)} equipos y {len(USUARIOS_INICIALES)} usuarios.")
    except PyMongoError as e:
        logging.error(f"Error al cargar datos iniciales: {e}")
    finally:
        if client:
            client.close()


if __name__ == "__main__":
    cargar_datos()
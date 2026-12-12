import logging
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import PyMongoError

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

URI = "mongodb://localhost:27017/"
NOMBRE_BD = "draftpulse_bd"


def conectar_bd():
    """Abre la conexión a MongoDB y verifica disponibilidad con ping."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    db = client[NOMBRE_BD]
    return client, db


def registrar_auditoria(db, usuario: str, rol: str, accion: str, detalle: str):
    """Guarda cada movimiento crítico en la colección 'auditoria_logs'."""
    db["auditoria_logs"].insert_one({
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "usuario": usuario,
        "rol": rol,
        "accion": accion,
        "detalle": detalle,
    })


# = = = = = Seguridad, Acceso por roles y Registro (find_one / insert_one) = = = = =

def autenticar_usuario(usuario: str, password: str):
    """Valida credenciales en la colección 'usuarios' y devuelve su rol."""
    client = None
    try:
        client, db = conectar_bd()
        user_doc = db["usuarios"].find_one(
            {"usuario": usuario.strip().lower(), "password": password.strip()},
            {"_id": 0}
        )
        if user_doc:
            logging.info(f"Inicio de sesión exitoso: {user_doc['usuario']} (Rol: {user_doc['rol']})")
        return user_doc
    except PyMongoError as e:
        logging.error(f"Error en autenticación: {e}")
        return None
    finally:
        if client:
            client.close()


def registrar_nuevo_manager(nombre_completo: str, usuario: str, password: str, nombre_equipo: str):
    """Crea una cuenta nueva con rol 'manager' y su equipo inicial en MongoDB."""
    client = None
    try:
        client, db = conectar_bd()
        usr_limpio = usuario.strip().lower()

        if db["usuarios"].find_one({"usuario": usr_limpio}):
            return False, "Ese nombre de usuario ya está registrado."

        if db["equipos_fantasy"].find_one({"nombre_equipo": nombre_equipo.strip()}):
            return False, "Ya existe un equipo con ese nombre."

        total_eq = db["equipos_fantasy"].count_documents({})
        nuevo_eq_id = f"EQ-{total_eq + 1:02d}"

        # Sincronizar jornadas jugadas para que entre parejo a la liga
        equipo_ref = db["equipos_fantasy"].find_one({})
        jornadas_actuales = len(equipo_ref.get("historial_jornadas", [])) if equipo_ref else 5
        historial_base = [{"jornada": j, "puntos": 50} for j in range(1, jornadas_actuales + 1)]

        # Insertar equipo fantasy base (formación 1-2-2-2)
        db["equipos_fantasy"].insert_one({
            "equipo_id": nuevo_eq_id,
            "nombre_equipo": nombre_equipo.strip(),
            "manager": nombre_completo.strip(),
            "presupuesto": 13.5,
            "capitan_id": "J22",
            "plantilla": ["J04", "J08", "J10", "J15", "J17", "J22", "J23"],
            "historial_jornadas": historial_base,
        })

        # Insertar credenciales en 'usuarios' con rol manager
        db["usuarios"].insert_one({
            "usuario": usr_limpio,
            "password": password.strip(),
            "rol": "manager",
            "nombre": nombre_completo.strip(),
            "equipo_id": nuevo_eq_id,
        })

        registrar_auditoria(db, usr_limpio, "manager", "REGISTRO", f"Nuevo equipo creado: {nombre_equipo.strip()}")
        return True, f"Cuenta creada con éxito. Ya puedes iniciar sesión como '{usr_limpio}'."
    except PyMongoError as e:
        logging.error(f"Error en registro de manager: {e}")
        return False, f"Error de base de datos: {e}"
    finally:
        if client:
            client.close()


# = = = = = Operación Read: Consultas con filtros, conteos y auditoría = = = = =

def buscar_futbolistas(texto: str = "", posicion: str = "Todas", precio_max: float = 20.0, solo_activos: bool = False):
    """Consulta futbolistas con $regex, $options ('i'), $or, $lte y .sort()."""
    client = None
    try:
        client, db = conectar_bd()
        filtro = {"precio": {"$lte": float(precio_max)}}

        if posicion != "Todas":
            filtro["posicion"] = posicion

        if solo_activos:
            filtro["activo"] = True

        if texto.strip():
            filtro["$or"] = [
                {"nombre": {"$regex": texto.strip(), "$options": "i"}},
                {"club": {"$regex": texto.strip(), "$options": "i"}},
            ]

        return list(db["futbolistas"].find(filtro, {"_id": 0}).sort("puntos_totales", -1))
    except PyMongoError as e:
        logging.error(f"Error al consultar futbolistas: {e}")
        return []
    finally:
        if client:
            client.close()


def obtener_metricas_resumen():
    """Usa count_documents() para obtener conteos rápidos de la BD."""
    client = None
    try:
        client, db = conectar_bd()
        return {
            "total_jugadores": db["futbolistas"].count_documents({}),
            "activos": db["futbolistas"].count_documents({"activo": True}),
            "estrellas": db["futbolistas"].count_documents({"puntos_totales": {"$gte": 45}}),
            "total_equipos": db["equipos_fantasy"].count_documents({}),
        }
    except PyMongoError as e:
        logging.error(f"Error al obtener métricas: {e}")
        return {"total_jugadores": 0, "activos": 0, "estrellas": 0, "total_equipos": 0}
    finally:
        if client:
            client.close()


def obtener_equipos():
    """Devuelve todos los equipos fantasy registrados."""
    client = None
    try:
        client, db = conectar_bd()
        return list(db["equipos_fantasy"].find({}, {"_id": 0}))
    except PyMongoError as e:
        logging.error(f"Error al obtener equipos: {e}")
        return []
    finally:
        if client:
            client.close()


def obtener_auditoria(limite: int = 20):
    """Consulta los últimos movimientos guardados en 'auditoria_logs'."""
    client = None
    try:
        client, db = conectar_bd()
        return list(db["auditoria_logs"].find({}, {"_id": 0}).sort("fecha", -1).limit(limite))
    except PyMongoError as e:
        logging.error(f"Error al leer auditoría: {e}")
        return []
    finally:
        if client:
            client.close()


# = = = = = Operación Create: Insertar documentos (insert_one) = = = = =

def registrar_futbolista(nuevo_jugador: dict, actor: str = "admin", rol: str = "admin"):
    """Inserta un nuevo futbolista validando rol admin y que el ID no exista."""
    if rol != "admin":
        return False, "Permiso denegado: solo el administrador puede dar de alta futbolistas."

    client = None
    try:
        client, db = conectar_bd()
        if db["futbolistas"].find_one({"jugador_id": nuevo_jugador["jugador_id"]}):
            return False, f"Ya existe un futbolista con ID {nuevo_jugador['jugador_id']}."

        res = db["futbolistas"].insert_one(nuevo_jugador)
        logging.info(f"Futbolista insertado con OID: {res.inserted_id}")
        registrar_auditoria(db, actor, rol, "ALTA FUTBOLISTA", f"Alta futbolista: {nuevo_jugador['nombre']} ({nuevo_jugador['jugador_id']})")
        return True, f"Futbolista '{nuevo_jugador['nombre']}' registrado correctamente."
    except PyMongoError as e:
        logging.error(f"Error al insertar futbolista: {e}")
        return False, f"Error de base de datos: {e}"
    finally:
        if client:
            client.close()


# = = = = = Operación Update: $set, $push, $pull, $addToSet y update_many = = = = =

def actualizar_futbolista(jugador_id: str, nuevo_precio: float, activo: bool, actor: str = "admin", rol: str = "admin"):
    """Actualiza precio y estado de un futbolista usando update_one + $set."""
    if rol != "admin":
        return False

    client = None
    try:
        client, db = conectar_bd()
        res = db["futbolistas"].update_one(
            {"jugador_id": jugador_id},
            {"$set": {"precio": float(nuevo_precio), "activo": activo}}
        )
        if res.matched_count > 0:
            registrar_auditoria(db, actor, rol, "EDICIÓN FUTBOLISTA", f"Editado {jugador_id}: €{nuevo_precio}M, activo={activo}")
        return res.matched_count > 0
    except PyMongoError as e:
        logging.error(f"Error al actualizar futbolista: {e}")
        return False
    finally:
        if client:
            client.close()


def gestionar_etiqueta(jugador_id: str, etiqueta: str, agregar: bool = True, actor: str = "admin", rol: str = "admin"):
    """Agrega ($addToSet sin duplicar) o quita ($pull) etiquetas del arreglo."""
    if rol != "admin":
        return False

    client = None
    try:
        client, db = conectar_bd()
        operador = "$addToSet" if agregar else "$pull"
        res = db["futbolistas"].update_one(
            {"jugador_id": jugador_id},
            {operador: {"etiquetas": etiqueta.strip()}}
        )
        if res.modified_count > 0:
            tipo_accion = "ETIQUETA AGREGADA" if agregar else "ETIQUETA ELIMINADA"
            registrar_auditoria(db, actor, rol, tipo_accion, f"Etiqueta '{etiqueta}' en {jugador_id}")
        return res.modified_count > 0
    except PyMongoError as e:
        logging.error(f"Error al modificar etiqueta: {e}")
        return False
    finally:
        if client:
            client.close()


def aplicar_estado_masivo_posicion(posicion: str, etiqueta_especial: str, actor: str = "admin", rol: str = "admin"):
    """Actualización masiva con update_many + $set para toda una posición."""
    if rol != "admin":
        return 0

    client = None
    try:
        client, db = conectar_bd()
        res = db["futbolistas"].update_many(
            {"posicion": posicion, "activo": True},
            {"$set": {"destacado_semana": etiqueta_especial}}
        )
        registrar_auditoria(db, actor, rol, "BONO MASIVO", f"Bono '{etiqueta_especial}' aplicado a {res.modified_count} {posicion}")
        return res.modified_count
    except PyMongoError as e:
        logging.error(f"Error en update_many: {e}")
        return 0
    finally:
        if client:
            client.close()


def cambiar_capitan(equipo_id: str, nuevo_capitan_id: str, actor: str, rol: str):
    """Asigna un nuevo capitán (puntos x2) usando update_one + $set."""
    if rol not in ["admin", "manager"]:
        return False, "Permiso denegado."

    client = None
    try:
        client, db = conectar_bd()
        equipo = db["equipos_fantasy"].find_one({"equipo_id": equipo_id})
        if not equipo or nuevo_capitan_id not in equipo.get("plantilla", []):
            return False, "El futbolista debe pertenecer a la plantilla."

        db["equipos_fantasy"].update_one(
            {"equipo_id": equipo_id},
            {"$set": {"capitan_id": nuevo_capitan_id}}
        )
        registrar_auditoria(db, actor, rol, "CAPITÁN", f"Equipo {equipo_id} asignó capitán a {nuevo_capitan_id}")
        return True, "Capitán actualizado correctamente (puntos x2)."
    except PyMongoError as e:
        logging.error(f"Error al cambiar capitán: {e}")
        return False, f"Error: {e}"
    finally:
        if client:
            client.close()


def fichar_jugador(equipo_id: str, sale_id: str, entra_id: str, actor: str = "manager", rol: str = "manager"):
    """Realiza un fichaje validando presupuesto con $pull, $push y $set."""
    if rol not in ["admin", "manager"]:
        return False, "Permiso denegado: tu rol es de solo lectura."

    client = None
    try:
        client, db = conectar_bd()
        equipo = db["equipos_fantasy"].find_one({"equipo_id": equipo_id})
        jug_sale = db["futbolistas"].find_one({"jugador_id": sale_id})
        jug_entra = db["futbolistas"].find_one({"jugador_id": entra_id})

        if not equipo or not jug_sale or not jug_entra:
            return False, "No se encontró el equipo o alguno de los futbolistas."

        if entra_id in equipo["plantilla"]:
            return False, "El futbolista ya forma parte de tu plantilla."

        if jug_sale["posicion"] != jug_entra["posicion"]:
            return False, f"Debes cambiar posición por posición ({jug_sale['posicion']} por {jug_entra['posicion']})."

        nuevo_presupuesto = round(equipo["presupuesto"] + jug_sale["precio"] - jug_entra["precio"], 2)
        if nuevo_presupuesto < 0:
            return False, f"Presupuesto insuficiente. Te faltan €{abs(nuevo_presupuesto):.1f}M."

        # Sacar jugador anterior con $pull
        db["equipos_fantasy"].update_one({"equipo_id": equipo_id}, {"$pull": {"plantilla": sale_id}})

        # Meter nuevo jugador con $push y actualizar saldo/capitán con $set
        nuevo_capitan = entra_id if equipo["capitan_id"] == sale_id else equipo["capitan_id"]
        db["equipos_fantasy"].update_one(
            {"equipo_id": equipo_id},
            {
                "$push": {"plantilla": entra_id},
                "$set": {"presupuesto": nuevo_presupuesto, "capitan_id": nuevo_capitan},
            }
        )

        registrar_auditoria(
            db, actor, rol, "FICHAJE",
            f"{equipo['nombre_equipo']}: sale {jug_sale['nombre']}, entra {jug_entra['nombre']}"
        )
        return True, f"Fichaje confirmado: {jug_entra['nombre']} entra por {jug_sale['nombre']} (Banco: €{nuevo_presupuesto:.1f}M)."
    except PyMongoError as e:
        logging.error(f"Error en fichaje: {e}")
        return False, f"Error al procesar fichaje: {e}"
    finally:
        if client:
            client.close()


def registrar_nueva_jornada(num_jornada: int, puntos_jornada_jugadores: dict, actor: str = "admin", rol: str = "admin"):
    """Suma puntos a cada futbolista ($set) y guarda la jornada en cada equipo ($push)."""
    if rol != "admin":
        return False, "Permiso denegado."

    client = None
    try:
        client, db = conectar_bd()

        # Actualizar puntos acumulados de cada futbolista
        for jid, pts_ganados in puntos_jornada_jugadores.items():
            jug = db["futbolistas"].find_one({"jugador_id": jid})
            if jug:
                nuevo_total = int(jug["puntos_totales"] + pts_ganados)
                db["futbolistas"].update_one(
                    {"jugador_id": jid},
                    {"$set": {"puntos_totales": nuevo_total}}
                )

        # Calcular y guardar puntaje de la jornada en cada equipo (capitán x2)
        equipos = list(db["equipos_fantasy"].find({}))
        for eq in equipos:
            jornadas_existentes = [j["jornada"] for j in eq.get("historial_jornadas", [])]
            if num_jornada in jornadas_existentes:
                continue

            total_equipo = 0
            for jid in eq["plantilla"]:
                pts = puntos_jornada_jugadores.get(jid, 0)
                total_equipo += pts * 2 if jid == eq["capitan_id"] else pts

            db["equipos_fantasy"].update_one(
                {"equipo_id": eq["equipo_id"]},
                {"$push": {"historial_jornadas": {"jornada": int(num_jornada), "puntos": int(total_equipo)}}}
            )

        registrar_auditoria(db, actor, rol, "CIERRE JORNADA", f"Jornada {num_jornada} procesada para {len(equipos)} equipos")
        return True, f"Jornada {num_jornada} cerrada y sumada en toda la liga."
    except PyMongoError as e:
        logging.error(f"Error al registrar jornada: {e}")
        return False, f"Error: {e}"
    finally:
        if client:
            client.close()


# = = = = = Operación Delete: Eliminación de documentos (delete_one) = = = = =

def eliminar_futbolista(jugador_id: str, actor: str = "admin", rol: str = "admin"):
    """Elimina un futbolista con delete_one() verificando que no esté en uso."""
    if rol != "admin":
        return False, "Permiso denegado."

    client = None
    try:
        client, db = conectar_bd()
        # Verificar que no pertenezca a alguna plantilla activa
        en_uso = db["equipos_fantasy"].find_one({"plantilla": jugador_id})
        if en_uso:
            return False, f"No se puede eliminar: pertenece al equipo '{en_uso['nombre_equipo']}'."

        res = db["futbolistas"].delete_one({"jugador_id": jugador_id})
        if res.deleted_count > 0:
            registrar_auditoria(db, actor, rol, "BAJA FUTBOLISTA", f"Eliminado futbolista ID {jugador_id}")
            return True, f"Futbolista {jugador_id} eliminado de la base de datos."
        return False, "No se encontró el futbolista."
    except PyMongoError as e:
        logging.error(f"Error al eliminar futbolista: {e}")
        return False, f"Error: {e}"
    finally:
        if client:
            client.close()


# = = = = = Consulta Aggregate: Suma acumulada jornada a jornada = = = = =

def obtener_tabla_posiciones(hasta_jornada: int = 99):
    """Pipeline ($unwind -> $match -> $group -> $sort) para acumular puntos por jornada."""
    client = None
    try:
        client, db = conectar_bd()
        pipeline = [
            {"$unwind": "$historial_jornadas"},
            {"$match": {"historial_jornadas.jornada": {"$lte": int(hasta_jornada)}}},
            {
                "$group": {
                    "_id": "$equipo_id",
                    "Equipo": {"$first": "$nombre_equipo"},
                    "Manager": {"$first": "$manager"},
                    "Jornadas": {"$sum": 1},
                    "Puntos_Acumulados": {"$sum": "$historial_jornadas.puntos"},
                    "Mejor_Fecha": {"$max": "$historial_jornadas.puntos"},
                }
            },
            {"$sort": {"Puntos_Acumulados": -1}},
        ]
        return list(db["equipos_fantasy"].aggregate(pipeline))
    except PyMongoError as e:
        logging.error(f"Error en agregación de tabla: {e}")
        return []
    finally:
        if client:
            client.close()


# Prueba rápida desde terminal (py src/database.py)
if __name__ == "__main__":
    print("--- Resumen BD ---")
    print(obtener_metricas_resumen())
    print("\n--- Tabla General (Jornadas 1 a 5) ---")
    for pos, fila in enumerate(obtener_tabla_posiciones(5), start=1):
        print(f"#{pos} {fila['Equipo']} ({fila['Manager']}): {fila['Puntos_Acumulados']} pts")
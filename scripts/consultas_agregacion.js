// Pipelines de agregacion y verificacion de indices en mongosh
use draftpulse_bd;

print("---- Tabla general acumulada (Jornada 1 a 3) ---- ");
printjson(
  db.equipos_fantasy.aggregate([
    { $unwind: "$historial_jornadas" },
    { $match: { "historial_jornadas.jornada": { $lte: 3 } } }, {$group: {
        _id: "$equipo_id",
        Equipo: { $first: "$nombre_equipo" },
        Manager: { $first: "$manager" },
        Jornadas: { $sum: 1 },
        Puntos_Acumulados: { $sum: "$historial_jornadas.puntos" },
        Mejor_Fecha: { $max: "$historial_jornadas.puntos" }
      }
    },
    { $sort: { Puntos_Acumulados: -1 } }
  ]).toArray()
);

print("\n---- Verificacion de indice compuesto explain() ----");
const plan = db.futbolistas.find({ posicion: "DEL" }).sort({ puntos_totales: -1 }).explain("executionStats");
print("Winning Plan:", JSON.stringify(plan.queryPlanner.winningPlan));
print("Documentos examinados:", plan.executionStats.totalDocsExamined);
print("Claves de indice examinadas:", plan.executionStats.totalKeysExamined);

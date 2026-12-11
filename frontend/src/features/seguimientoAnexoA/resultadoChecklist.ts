// Escala de calificación del checklist de revisión de controles (Anexo A) — definida
// aquí una sola vez para que, cuando se construya el checklist en sí (fila por
// control), reutilice exactamente estos mismos valores en vez de redefinirlos.
export type ResultadoChecklist = 'C' | 'CP' | 'NC' | 'NE' | 'NA';

export const ORDEN_RESULTADO_CHECKLIST: ResultadoChecklist[] = ['C', 'CP', 'NC', 'NE', 'NA'];

export const NOMBRE_RESULTADO_CHECKLIST: Record<ResultadoChecklist, string> = {
  C: 'C - Cumple',
  CP: 'CP - Cumple parcialmente',
  NC: 'NC - No cumple',
  NE: 'NE - No evidenciado',
  NA: 'NA - No aplica',
};

export const CRITERIO_RESULTADO_CHECKLIST: Record<ResultadoChecklist, string> = {
  C: 'Existe lineamiento aplicable y evidencia suficiente, vigente y coherente que demuestra su implementación.',
  CP:
    'El control está diseñado o aplicado, pero existen faltantes de evidencia, inconsistencias, cobertura ' +
    'insuficiente o aplicación no uniforme.',
  NC: 'No existe control suficiente o la evidencia demuestra incumplimiento frente al requisito definido.',
  NE: 'Durante la revisión no se obtuvo evidencia suficiente para concluir; requiere validación posterior.',
  NA: 'El criterio no aplica al contexto, alcance o naturaleza de la entidad; se excluye del cálculo de cumplimiento.',
};

// Semáforo sugerido para cuando el checklist muestre el resultado de cada control.
export const COLOR_RESULTADO_CHECKLIST: Record<ResultadoChecklist, string> = {
  C: 'green',
  CP: 'gold',
  NC: 'red',
  NE: 'default',
  NA: 'default',
};

// Cuánto vale cada resultado hacia el % de cumplimiento de su pregunta — mismo criterio
// que RespuestaChecklistPersonas.PUNTAJE_POR_RESULTADO en el backend (ambos deben
// coincidir siempre). Sin responder ('') cuenta como 0, igual que No cumple/No evidenciado.
// 'NA' no tiene puntaje: se excluye del promedio en vez de contar como 0 (ver
// calcularPorcentaje en ChecklistAnexoAModal/ChecklistPersonasModal).
export const PUNTAJE_RESULTADO_CHECKLIST: Record<string, number> = {
  C: 100,
  CP: 50,
  NC: 0,
  NE: 0,
  '': 0,
};

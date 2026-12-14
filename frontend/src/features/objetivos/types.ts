export type EstadoEjecucionActividad = 'PENDIENTE' | 'VENCIDA' | 'COMPLETADA';
export type PeriodoActividad = 'MENSUAL' | 'TRIMESTRAL' | 'SEMESTRAL' | 'ANUAL' | '';

export interface ArchivoAdjuntoActividad {
  id: number;
  seguimiento: number;
  archivo: string;
  subido_en: string;
}

export interface SeguimientoActividadObjetivo {
  id: number;
  actividad: number;
  periodo: string;
  plazo: string | null;
  notas: string;
  estado: EstadoEjecucionActividad;
  archivos_adjuntos: ArchivoAdjuntoActividad[];
}

export interface SeguimientoActividadObjetivoInput {
  actividad: number;
  periodo: string;
  plazo: string | null;
  notas: string;
}

export interface ActividadObjetivo {
  id: number;
  objetivo: number;
  actividad: string;
  responsables: string;
  recursos: string;
  periodo: PeriodoActividad;
  estado_ejecucion: EstadoEjecucionActividad;
  seguimientos_count: number;
  periodo_actual: string;
  seguimiento_al_dia: boolean;
  periodos_atrasados_adicionales: number;
}

export interface ActividadObjetivoInput {
  objetivo: number;
  actividad: string;
  responsables: string;
  recursos: string;
  periodo: PeriodoActividad;
}

export interface Objetivo {
  id: number;
  objetivo: string;
  componente_politica: string;
  procesos_asociados: number[];
  procesos_nombres: string[];
  responsables_seguimiento: string;
  indicador_desempeno: string;
  indicadores: number[];
  indicadores_codigos: string[];
  indicadores_nombres: string[];
  meta_indicador: string;
  actividades: ActividadObjetivo[];
}

export interface ObjetivoInput {
  objetivo: string;
  componente_politica: string;
  procesos_asociados: number[];
  responsables_seguimiento: string;
  indicador_desempeno: string;
  indicadores: number[];
  meta_indicador: string;
}

import type { NivelDeRiesgo } from './nivelRiesgo';

export type OrigenAmenaza = 'HUMANA_INTENCIONAL' | 'HUMANA_NO_INTENCIONAL' | 'TECNICA' | 'AMBIENTAL';

export interface Amenaza {
  id: number;
  nombre: string;
  descripcion: string;
  origen: OrigenAmenaza;
}

export type OpcionTratamiento = 'MITIGAR' | 'TRANSFERIR' | 'EVITAR' | 'ACEPTAR';
export type EstadoTratamiento = 'PENDIENTE' | 'VENCIDO' | 'COMPLETADO';
export type FrecuenciaTratamiento = 'MENSUAL' | 'TRIMESTRAL' | 'SEMESTRAL' | 'ANUAL' | '';

export interface ArchivoAdjuntoTratamiento {
  id: number;
  seguimiento: number;
  archivo: string;
  subido_en: string;
}

export interface SeguimientoTratamientoRiesgo {
  id: number;
  tratamiento: number;
  periodo: string;
  plazo: string | null;
  fecha_cierre: string | null;
  notas: string;
  probabilidad_residual: number | null;
  impacto_residual: number | null;
  riesgo_residual: number | null;
  nivel_de_riesgo_residual: NivelDeRiesgo | null;
  archivos_adjuntos: ArchivoAdjuntoTratamiento[];
  estado: EstadoTratamiento;
}

export interface SeguimientoTratamientoRiesgoInput {
  tratamiento: number;
  periodo: string;
  plazo: string | null;
  fecha_cierre: string | null;
  notas: string;
  probabilidad_residual: number | null;
  impacto_residual: number | null;
}

export interface TratamientoRiesgo {
  id: number;
  riesgo: number;
  opcion: OpcionTratamiento;
  accion_mitigacion: string;
  recursos_necesarios: string;
  responsables: number[];
  responsables_nombres: string[];
  evidencias_esperadas: string;
  frecuencia: FrecuenciaTratamiento;
  archivos_adjuntos: ArchivoAdjuntoTratamiento[];
  estado: EstadoTratamiento;
  riesgo_residual: number | null;
  nivel_de_riesgo_residual: NivelDeRiesgo | null;
  seguimientos_count: number;
  periodo_actual: string;
  seguimiento_al_dia: boolean;
  periodos_atrasados_adicionales: number;
}

export interface TratamientoRiesgoInput {
  riesgo: number;
  opcion: OpcionTratamiento;
  accion_mitigacion: string;
  recursos_necesarios: string;
  responsables: number[];
  evidencias_esperadas: string;
  frecuencia: FrecuenciaTratamiento;
}

export interface Riesgo {
  id: number;
  codigo: string;
  activos: number[];
  activos_nombres: string[];
  amenaza: number;
  amenaza_nombre: string;
  amenaza_descripcion: string;
  descripcion: string;
  probabilidad: number;
  impacto: number;
  riesgo_inherente: number;
  nivel_de_riesgo: NivelDeRiesgo;
  propietarios_riesgo: number[];
  propietarios_nombres: string[];
  controles: number[];
  esta_activo: boolean;
  fecha_identificacion: string;
  tratamientos: TratamientoRiesgo[];
}

export interface RiesgoInput {
  activos: number[];
  amenaza: number;
  descripcion: string;
  probabilidad: number;
  impacto: number;
  propietarios_riesgo: number[];
  controles: number[];
  esta_activo: boolean;
}

export interface AmenazaInput {
  nombre: string;
  descripcion: string;
  origen: OrigenAmenaza;
}

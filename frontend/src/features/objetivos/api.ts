import { apiClient } from '../../shared/api/client';
import { descargarArchivo } from '../../shared/api/descargarArchivo';
import type {
  ActividadObjetivo,
  ActividadObjetivoInput,
  ArchivoAdjuntoActividad,
  Objetivo,
  ObjetivoInput,
  SeguimientoActividadObjetivo,
  SeguimientoActividadObjetivoInput,
} from './types';

export async function fetchObjetivos() {
  const { data } = await apiClient.get<{ results: Objetivo[]; count: number }>('/objetivos/');
  return data;
}

export async function crearObjetivo(payload: ObjetivoInput) {
  const { data } = await apiClient.post<Objetivo>('/objetivos/', payload);
  return data;
}

export async function actualizarObjetivo(id: number, payload: ObjetivoInput) {
  const { data } = await apiClient.put<Objetivo>(`/objetivos/${id}/`, payload);
  return data;
}

export async function eliminarObjetivo(id: number) {
  await apiClient.delete(`/objetivos/${id}/`);
}

export async function fetchTodasLasActividades() {
  const { data } = await apiClient.get<{ results: ActividadObjetivo[]; count: number }>('/actividades-objetivo/');
  return data;
}

export async function fetchActividades(objetivoId: number) {
  const { data } = await apiClient.get<{ results: ActividadObjetivo[]; count: number }>('/actividades-objetivo/', {
    params: { objetivo: objetivoId },
  });
  return data;
}

export async function crearActividad(payload: ActividadObjetivoInput) {
  const { data } = await apiClient.post<ActividadObjetivo>('/actividades-objetivo/', payload);
  return data;
}

export async function actualizarActividad(id: number, payload: ActividadObjetivoInput) {
  const { data } = await apiClient.put<ActividadObjetivo>(`/actividades-objetivo/${id}/`, payload);
  return data;
}

export async function eliminarActividad(id: number) {
  await apiClient.delete(`/actividades-objetivo/${id}/`);
}

export async function fetchSeguimientosActividad(actividadId: number) {
  const { data } = await apiClient.get<{ results: SeguimientoActividadObjetivo[]; count: number }>(
    '/seguimientos-actividad-objetivo/',
    { params: { actividad: actividadId } },
  );
  return data;
}

export async function crearSeguimientoActividad(payload: SeguimientoActividadObjetivoInput) {
  const { data } = await apiClient.post<SeguimientoActividadObjetivo>(
    '/seguimientos-actividad-objetivo/',
    payload,
  );
  return data;
}

export async function actualizarSeguimientoActividad(id: number, payload: SeguimientoActividadObjetivoInput) {
  const { data } = await apiClient.put<SeguimientoActividadObjetivo>(
    `/seguimientos-actividad-objetivo/${id}/`,
    payload,
  );
  return data;
}

export async function eliminarSeguimientoActividad(id: number) {
  await apiClient.delete(`/seguimientos-actividad-objetivo/${id}/`);
}

export async function subirArchivoActividad(seguimientoId: number, archivo: File) {
  const formData = new FormData();
  formData.append('seguimiento', String(seguimientoId));
  formData.append('archivo', archivo);
  const { data } = await apiClient.post<ArchivoAdjuntoActividad>('/archivos-adjuntos-actividad/', formData);
  return data;
}

export async function eliminarArchivoActividad(id: number) {
  await apiClient.delete(`/archivos-adjuntos-actividad/${id}/`);
}

export interface FiltrosFichaObjetivos {
  objetivos?: number[];
  anio?: number;
}

export async function descargarFichaObjetivos(filtros: FiltrosFichaObjetivos = {}) {
  const params = new URLSearchParams();
  filtros.objetivos?.forEach((id) => params.append('objetivo', String(id)));
  if (filtros.anio) params.set('anio', String(filtros.anio));
  const query = params.toString();
  await descargarArchivo(
    `/objetivos/ficha-xlsx/${query ? `?${query}` : ''}`,
    'FO-860-16_Ficha_tecnica_objetivos.xlsx',
  );
}

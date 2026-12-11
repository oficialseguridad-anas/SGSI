import { apiClient } from '../../shared/api/client';
import { descargarArchivo } from '../../shared/api/descargarArchivo';
import type { Documento, DocumentoInput, VersionDocumento, VersionDocumentoInput } from './types';

export async function fetchDocumentos() {
  const { data } = await apiClient.get<{ results: Documento[]; count: number }>('/documentos/');
  return data;
}

function construirFormData<T extends object>(payload: T) {
  const formData = new FormData();
  Object.entries(payload).forEach(([clave, valor]) => {
    if (valor === null || valor === undefined) return;
    // Un array (ej. `propietarios`/`aprobadores`, M2M) se manda como varias entradas
    // con la misma clave — así es como DRF interpreta una lista en multipart/form-data
    // (igual que los filtros repetidos `?nivel=ALTO&nivel=CRITICO` en las descargas de
    // riesgos). Si el array queda vacío, no se agrega ninguna entrada: omitir la clave
    // por completo es lo que hace que el backend limpie la relación a vacío.
    if (Array.isArray(valor)) {
      valor.forEach((elemento) => formData.append(clave, String(elemento)));
      return;
    }
    formData.append(clave, valor instanceof File ? valor : String(valor));
  });
  return formData;
}

export async function crearDocumento(payload: DocumentoInput) {
  const { data } = await apiClient.post<Documento>('/documentos/', construirFormData(payload));
  return data;
}

export async function actualizarDocumento(id: number, payload: DocumentoInput) {
  const { data } = await apiClient.put<Documento>(`/documentos/${id}/`, construirFormData(payload));
  return data;
}

export async function eliminarDocumento(id: number) {
  await apiClient.delete(`/documentos/${id}/`);
}

export async function fetchVersionesDocumento(documentoId: number) {
  const { data } = await apiClient.get<{ results: VersionDocumento[]; count: number }>('/versiones-documento/', {
    params: { documento: documentoId },
  });
  return data;
}

export async function crearVersionDocumento(payload: VersionDocumentoInput) {
  const { data } = await apiClient.post<VersionDocumento>('/versiones-documento/', construirFormData(payload));
  return data;
}

export async function descargarListadoMaestro() {
  await descargarArchivo('/documentos-listado-maestro/', 'Listado_Maestro_de_Documentos_SGSI.xlsx');
}

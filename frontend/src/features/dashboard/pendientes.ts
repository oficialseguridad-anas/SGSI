import { useQuery } from '@tanstack/react-query';
import { useAuth } from '../../app/AuthContext';
import { fetchIndicadores } from '../indicadores/api';
import { fetchTodasLasActividades } from '../objetivos/api';
import { fetchRiesgos } from '../riesgos/api';

export interface ItemPendiente {
  id: string;
  modulo: 'Indicadores' | 'Objetivos' | 'Riesgos';
  codigo: string;
  nombre: string;
  periodoFaltante: string;
  atrasadosAdicionales: number;
  link: string;
}

const NOMBRE_OPCION_TRATAMIENTO: Record<string, string> = {
  MITIGAR: 'Mitigar',
  TRANSFERIR: 'Transferir',
  EVITAR: 'Evitar',
  ACEPTAR: 'Aceptar',
};

/** Seguimientos pendientes en los módulos con periodicidad (Indicadores, Objetivos y
 * Riesgos): elementos cuyo periodo actualmente exigido (según su frecuencia) todavía
 * no tiene un seguimiento registrado — ver `Indicador.seguimiento_al_dia` /
 * `ActividadObjetivo.seguimiento_al_dia` / `TratamientoRiesgo.seguimiento_al_dia` en
 * el backend. */
export function usePendientesSeguimiento() {
  const { hasPerm } = useAuth();
  const puedeVerIndicadores = hasPerm('indicadores.view_indicador');
  const puedeVerObjetivos = hasPerm('objetivos.view_actividadobjetivo');
  const puedeVerRiesgos = hasPerm('riesgos.view_tratamientoriesgo');

  const indicadores = useQuery({
    queryKey: ['indicadores'],
    queryFn: fetchIndicadores,
    enabled: puedeVerIndicadores,
  });
  const actividades = useQuery({
    queryKey: ['todas-actividades'],
    queryFn: fetchTodasLasActividades,
    enabled: puedeVerObjetivos,
  });
  const riesgos = useQuery({
    queryKey: ['riesgos'],
    queryFn: fetchRiesgos,
    enabled: puedeVerRiesgos,
  });

  const pendientesIndicadores: ItemPendiente[] = (indicadores.data?.results ?? [])
    .filter((i) => !i.seguimiento_al_dia)
    .map((i) => ({
      id: `indicador-${i.id}`,
      modulo: 'Indicadores',
      codigo: i.codigo,
      nombre: i.nombre,
      periodoFaltante: i.periodo_actual,
      atrasadosAdicionales: i.periodos_atrasados_adicionales,
      link: '/indicadores',
    }));

  const pendientesActividades: ItemPendiente[] = (actividades.data?.results ?? [])
    .filter((a) => !a.seguimiento_al_dia)
    .map((a) => ({
      id: `actividad-${a.id}`,
      modulo: 'Objetivos',
      codigo: `Actividad #${a.id}`,
      nombre: a.actividad,
      periodoFaltante: a.periodo_actual,
      atrasadosAdicionales: a.periodos_atrasados_adicionales,
      link: '/objetivos',
    }));

  const pendientesTratamientos: ItemPendiente[] = (riesgos.data?.results ?? [])
    .flatMap((r) => r.tratamientos.map((t) => ({ riesgo: r, tratamiento: t })))
    .filter(({ tratamiento }) => !tratamiento.seguimiento_al_dia)
    .map(({ riesgo, tratamiento }) => ({
      id: `tratamiento-${tratamiento.id}`,
      modulo: 'Riesgos' as const,
      codigo: riesgo.codigo,
      nombre: NOMBRE_OPCION_TRATAMIENTO[tratamiento.opcion] ?? tratamiento.opcion,
      periodoFaltante: tratamiento.periodo_actual,
      atrasadosAdicionales: tratamiento.periodos_atrasados_adicionales,
      link: '/riesgos',
    }));

  return {
    pendientes: [...pendientesIndicadores, ...pendientesActividades, ...pendientesTratamientos],
    pendientesIndicadores,
    pendientesActividades,
    pendientesTratamientos,
    isLoading:
      (puedeVerIndicadores && indicadores.isLoading) ||
      (puedeVerObjetivos && actividades.isLoading) ||
      (puedeVerRiesgos && riesgos.isLoading),
  };
}

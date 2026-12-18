import type { Empleado } from '../../features/accounts/types';

/** Construye las opciones de un <Select> de empleados: excluye a los marcados como
 * inactivos para que no se puedan elegir en asignaciones nuevas, pero conserva a
 * cualquiera que ya esté asignado en el registro que se está editando (idsAsignados),
 * para no "perder" esa asignación existente de la vista. */
export function construirOpcionesEmpleados(
  empleados: Empleado[] | undefined,
  idsAsignados: Array<number | null | undefined> = [],
) {
  const asignados = new Set(idsAsignados.filter((id): id is number => id != null));
  return (empleados ?? [])
    .filter((e) => e.activo || asignados.has(e.id))
    .map((e) => ({
      value: e.id,
      label: e.cargo ? `${e.nombre_completo} (${e.cargo})` : e.nombre_completo,
    }));
}

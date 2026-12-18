import type { ColorScheme } from './colorScheme';

/** Colores de "chrome" (texto, bordes) usados por las gráficas de echarts del
 * dashboard — no son parte de la paleta de datos (esa nunca se tematiza, ver el
 * comentario en cada Grafica*.tsx), son solo lo que hace falta ajustar para que el
 * texto siga siendo legible tanto en modo claro como oscuro. */
export interface ColoresTextoGrafica {
  /** Legend, ejes, encabezados de tabla — antes `#52514e` fijo. */
  texto: string;
  /** Número grande al centro de una dona — antes `#0b0b0b` fijo. */
  textoFuerte: string;
  /** Subtítulo pequeño bajo el número grande — antes `#898781` fijo. */
  textoSuave: string;
  /** Borde de tabla (encabezado) — antes `#e1e0d9` fijo. */
  borde: string;
  /** Borde de tabla (filas) — antes `#f0efec` fijo. */
  bordeSuave: string;
}

export function coloresTextoGrafica(scheme: ColorScheme): ColoresTextoGrafica {
  if (scheme === 'dark') {
    return {
      texto: 'rgba(255,255,255,0.75)',
      textoFuerte: 'rgba(255,255,255,0.95)',
      textoSuave: 'rgba(255,255,255,0.55)',
      borde: 'rgba(255,255,255,0.2)',
      bordeSuave: 'rgba(255,255,255,0.1)',
    };
  }
  return {
    texto: '#52514e',
    textoFuerte: '#0b0b0b',
    textoSuave: '#898781',
    borde: '#e1e0d9',
    bordeSuave: '#f0efec',
  };
}

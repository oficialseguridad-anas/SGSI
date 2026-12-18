// Paleta institucional de ANAS WAYUU E.P.S.I. (tomada de epsianaswayuu.com y el logo de la entidad).
export const BRAND = {
  tealDark: '#0B5C53',
  teal: '#12746A',
  tealLight: '#2A8C7F',
  orange: '#F2701D',
  gold: '#F5A623',
  red: '#E2231A',
  bg: '#F4F7F6',
  // Fondo del área de contenido y de las tarjetas en modo oscuro — no son parte de la
  // identidad de marca en sí, pero se definen aquí para mantener toda la paleta junta.
  bgDark: '#0f1715',
  surfaceDark: '#16201d',
  // Acento teal para texto/bordes en modo oscuro — `teal` normal (#12746A) contrasta
  // mal (~3:1) contra `bgDark`/`surfaceDark`; este tono más claro da >11:1.
  tealAccentDark: '#5EEAD4',
} as const;

export const LOGO_SRC = '/logo-anaswayuu.png';

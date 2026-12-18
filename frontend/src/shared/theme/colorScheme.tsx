import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

export type ColorScheme = 'light' | 'dark';

const STORAGE_KEY = 'sgsi_color_scheme';

interface ColorSchemeContextValue {
  scheme: ColorScheme;
  toggle: () => void;
}

const ColorSchemeContext = createContext<ColorSchemeContextValue | null>(null);

function leerPreferenciaGuardada(): ColorScheme | null {
  try {
    const guardado = window.localStorage.getItem(STORAGE_KEY);
    return guardado === 'light' || guardado === 'dark' ? guardado : null;
  } catch {
    // localStorage puede fallar en navegación privada estricta — no es crítico, se usa
    // la preferencia del sistema en su lugar.
    return null;
  }
}

function preferenciaDelSistema(): ColorScheme {
  return window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

export function ColorSchemeProvider({ children }: { children: ReactNode }) {
  const [scheme, setScheme] = useState<ColorScheme>(() => leerPreferenciaGuardada() ?? preferenciaDelSistema());

  useEffect(() => {
    document.documentElement.dataset.theme = scheme;
    try {
      window.localStorage.setItem(STORAGE_KEY, scheme);
    } catch {
      // Igual que arriba: si no se puede persistir, el toggle sigue funcionando en memoria.
    }
  }, [scheme]);

  const value = useMemo<ColorSchemeContextValue>(
    () => ({
      scheme,
      toggle: () => setScheme((actual) => (actual === 'light' ? 'dark' : 'light')),
    }),
    [scheme],
  );

  return <ColorSchemeContext.Provider value={value}>{children}</ColorSchemeContext.Provider>;
}

export function useColorScheme() {
  const contexto = useContext(ColorSchemeContext);
  if (!contexto) throw new Error('useColorScheme debe usarse dentro de <ColorSchemeProvider>');
  return contexto;
}

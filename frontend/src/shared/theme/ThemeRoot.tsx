import { ConfigProvider, theme as antdTheme } from 'antd';
import esES from 'antd/locale/es_ES';
import type { ReactNode } from 'react';
import { useColorScheme } from './colorScheme';
import { BRAND } from './brand';

/** Centraliza el tema de antd (tokens + algoritmo claro/oscuro) para que tanto el
 * `ConfigProvider` como cualquier componente que necesite saber el esquema activo
 * (ej. el botón de alternar en el header) lean del mismo `useColorScheme`. */
export function ThemeRoot({ children }: { children: ReactNode }) {
  const { scheme } = useColorScheme();
  const esOscuro = scheme === 'dark';

  return (
    <ConfigProvider
      locale={esES}
      theme={{
        algorithm: esOscuro ? antdTheme.darkAlgorithm : antdTheme.defaultAlgorithm,
        token: {
          colorPrimary: BRAND.teal,
          colorLink: BRAND.teal,
          colorInfo: BRAND.teal,
          borderRadius: 8,
          fontFamily:
            "'Inter Variable', -apple-system, 'Segoe UI', Roboto, system-ui, sans-serif",
          fontSize: 13,
          fontSizeLG: 15,
          fontSizeSM: 12,
          ...(esOscuro ? { colorBgLayout: BRAND.bgDark, colorBgContainer: BRAND.surfaceDark } : { colorBgLayout: BRAND.bg }),
        },
        components: {
          Layout: {
            siderBg: BRAND.tealDark,
            headerBg: BRAND.tealDark,
            bodyBg: esOscuro ? BRAND.bgDark : BRAND.bg,
          },
          Menu: {
            darkItemBg: BRAND.tealDark,
            darkItemColor: 'rgba(255,255,255,0.78)',
            darkItemHoverBg: 'rgba(255,255,255,0.08)',
            darkItemHoverColor: '#ffffff',
            darkItemSelectedBg: BRAND.orange,
            darkItemSelectedColor: '#ffffff',
            darkSubMenuItemBg: '#094942',
            darkPopupBg: BRAND.tealDark,
            darkGroupTitleColor: 'rgba(255,255,255,0.4)',
            groupTitleFontSize: 11,
            groupTitleLineHeight: 2.6,
            itemBorderRadius: 8,
            subMenuItemBorderRadius: 8,
            itemMarginInline: 8,
            itemMarginBlock: 4,
            itemHeight: 42,
            iconSize: 16,
            iconMarginInlineEnd: 10,
          },
          Card: {
            borderRadiusLG: 10,
          },
          Button: {
            fontWeight: 600,
            borderRadius: 10,
            controlHeight: 34,
            controlHeightLG: 42,
            controlHeightSM: 28,
            paddingInline: 18,
            paddingInlineLG: 22,
            defaultBorderColor: esOscuro ? BRAND.tealAccentDark : BRAND.teal,
            defaultColor: esOscuro ? BRAND.tealAccentDark : BRAND.teal,
            defaultShadow: '0 1px 2px rgba(0,0,0,0.06)',
            primaryShadow: `0 3px 10px ${BRAND.teal}4d`,
          },
        },
      }}
    >
      {children}
    </ConfigProvider>
  );
}

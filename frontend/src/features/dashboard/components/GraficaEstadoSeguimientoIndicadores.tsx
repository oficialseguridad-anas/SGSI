import { useQuery } from '@tanstack/react-query';
import { Button, Empty, Skeleton } from 'antd';
import ReactECharts from 'echarts-for-react';
import { useMemo, useState } from 'react';
import { coloresTextoGrafica } from '../../../shared/theme/chartColors';
import { useColorScheme } from '../../../shared/theme/colorScheme';
import { fetchIndicadores } from '../../indicadores/api';

// Mismos colores que la columna "Estado de seguimiento" de la tabla de Indicadores.
const ESTILO = {
  alDia: { color: '#0ca30c', claro: '#6fd66f', etiqueta: 'Al día' },
  pendiente: { color: '#d03b3b', claro: '#f18b8b', etiqueta: 'Pendiente' },
};
const ORDEN: (keyof typeof ESTILO)[] = ['alDia', 'pendiente'];

export function GraficaEstadoSeguimientoIndicadores() {
  const { data, isLoading } = useQuery({ queryKey: ['indicadores'], queryFn: fetchIndicadores });
  const [vistaTabla, setVistaTabla] = useState(false);

  const conteos = useMemo(() => {
    const base = { alDia: 0, pendiente: 0 };
    for (const indicador of data?.results ?? []) {
      if (indicador.seguimiento_al_dia) base.alDia += 1;
      else base.pendiente += 1;
    }
    return base;
  }, [data]);

  const total = conteos.alDia + conteos.pendiente;

  const { scheme } = useColorScheme();

  const colores = coloresTextoGrafica(scheme);

  const opcionGrafica = useMemo(
    () => ({
      animationDuration: 900,
      animationEasing: 'elasticOut' as const,
      tooltip: {
        trigger: 'item' as const,
        backgroundColor: 'rgba(17,17,17,0.92)',
        borderWidth: 0,
        padding: [8, 12],
        textStyle: { color: '#fff', fontSize: 13 },
        formatter: (p: { name: string; value: number; percent: number }) =>
          `<strong>${p.value}</strong> indicadores · ${p.name} (${p.percent}%)`,
      },
      legend: {
        bottom: 2,
        icon: 'circle' as const,
        itemWidth: 10,
        itemHeight: 10,
        itemGap: 18,
        textStyle: { color: colores.texto, fontSize: 12 },
        formatter: (name: string) => {
          const clave = ORDEN.find((k) => ESTILO[k].etiqueta === name);
          return clave ? `${name}  ${conteos[clave]}` : name;
        },
      },
      series: [
        {
          name: 'Estado de seguimiento',
          type: 'pie' as const,
          radius: ['56%', '80%'],
          center: ['50%', '44%'],
          avoidLabelOverlap: true,
          label: { show: false },
          labelLine: { show: false },
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 3,
            shadowBlur: 14,
            shadowColor: 'rgba(11,11,11,0.16)',
          },
          emphasis: {
            scale: true,
            scaleSize: 6,
            itemStyle: { shadowBlur: 22, shadowColor: 'rgba(11,11,11,0.32)' },
          },
          data: ORDEN.map((clave) => ({
            name: ESTILO[clave].etiqueta,
            value: conteos[clave],
            itemStyle: {
              color: {
                type: 'radial' as const,
                x: 0.5,
                y: 0.5,
                r: 0.9,
                colorStops: [
                  { offset: 0, color: ESTILO[clave].claro },
                  { offset: 1, color: ESTILO[clave].color },
                ],
              },
            },
          })),
        },
      ],
      graphic: [
        {
          type: 'text' as const,
          left: 'center' as const,
          top: '36%',
          style: { text: String(total), fontSize: 34, fontWeight: 700, fill: colores.textoFuerte },
        },
        {
          type: 'text' as const,
          left: 'center' as const,
          top: '46%',
          style: { text: 'indicadores', fontSize: 13, fill: colores.textoSuave },
        },
      ],
    }),
    [conteos, total, scheme],
  );

  if (isLoading) {
    return <Skeleton active paragraph={{ rows: 4 }} />;
  }

  if (total === 0) {
    return <Empty description="Todavía no hay indicadores registrados" />;
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 4 }}>
        <Button size="small" type="text" onClick={() => setVistaTabla((v) => !v)}>
          {vistaTabla ? 'Ver gráfica' : 'Ver como tabla'}
        </Button>
      </div>

      {vistaTabla ? (
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
          <thead>
            <tr style={{ textAlign: 'left', color: colores.texto, borderBottom: `1px solid ${colores.borde}` }}>
              <th style={{ padding: '6px 8px', fontWeight: 500 }}>Estado</th>
              <th style={{ padding: '6px 8px', fontWeight: 500 }}>Indicadores</th>
              <th style={{ padding: '6px 8px', fontWeight: 500 }}>Porcentaje</th>
            </tr>
          </thead>
          <tbody>
            {ORDEN.map((clave) => (
              <tr key={clave} style={{ borderBottom: `1px solid ${colores.bordeSuave}` }}>
                <td style={{ padding: '6px 8px' }}>
                  <span
                    style={{
                      display: 'inline-block',
                      width: 10,
                      height: 10,
                      borderRadius: 2,
                      background: ESTILO[clave].color,
                      marginRight: 8,
                    }}
                  />
                  {ESTILO[clave].etiqueta}
                </td>
                <td style={{ padding: '6px 8px', fontVariantNumeric: 'tabular-nums' }}>{conteos[clave]}</td>
                <td style={{ padding: '6px 8px', fontVariantNumeric: 'tabular-nums' }}>
                  {total ? Math.round((conteos[clave] / total) * 100) : 0}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <ReactECharts
          option={opcionGrafica}
          style={{ height: 260, width: '100%' }}
          aria-label={`Estado de seguimiento: ${ORDEN.map((k) => `${ESTILO[k].etiqueta} ${conteos[k]}`).join(', ')}`}
        />
      )}
    </div>
  );
}

import { useQuery } from '@tanstack/react-query';
import { Button, Empty, Skeleton } from 'antd';
import ReactECharts from 'echarts-for-react';
import { useMemo, useState } from 'react';
import { coloresTextoGrafica } from '../../../shared/theme/chartColors';
import { useColorScheme } from '../../../shared/theme/colorScheme';
import { fetchHallazgos } from '../../auditorias/api';

// Categorías mutuamente excluyentes: un hallazgo puede tener a la vez los tipos "No
// conformidad" y "Acción de mejora" (tipos es un M2M), así que clasificar por tipo
// directamente duplica el conteo y los porcentajes no cuadran con el total. Aquí cada
// hallazgo cae en una sola de estas tres categorías, por lo que las barras sí suman el
// total de hallazgos mostrado.
const ESTILO = {
  SOLO_NC: { color: '#eb6834', claro: '#f6b48f', etiqueta: 'Solo No conformidad', descripcion: 'Solo No conformidad' },
  SOLO_AM: { color: '#2a78d6', claro: '#9ec5f4', etiqueta: 'Solo Acción de mejora', descripcion: 'Solo Acción de mejora' },
  AMBOS: {
    color: '#7a4ac2',
    claro: '#c9b3ed',
    etiqueta: 'Ambos tipos',
    descripcion: 'No conformidad y Acción de mejora',
  },
};
const ORDEN: (keyof typeof ESTILO)[] = ['SOLO_NC', 'SOLO_AM', 'AMBOS'];

export function GraficaHallazgosTipo() {
  const { data, isLoading } = useQuery({ queryKey: ['hallazgos'], queryFn: fetchHallazgos });
  const [vistaTabla, setVistaTabla] = useState(false);

  const { conteos, totalHallazgos } = useMemo(() => {
    const base = { SOLO_NC: 0, SOLO_AM: 0, AMBOS: 0 };
    const hallazgos = data?.results ?? [];
    let total = 0;
    for (const hallazgo of hallazgos) {
      const esNC = hallazgo.tipos_codigos.includes('NC');
      const esAM = hallazgo.tipos_codigos.includes('AM');
      if (esNC && esAM) {
        base.AMBOS += 1;
        total += 1;
      } else if (esNC) {
        base.SOLO_NC += 1;
        total += 1;
      } else if (esAM) {
        base.SOLO_AM += 1;
        total += 1;
      }
    }
    return { conteos: base, totalHallazgos: total };
  }, [data]);

  const { scheme } = useColorScheme();

  const colores = coloresTextoGrafica(scheme);

  const opcionGrafica = useMemo(
    () => ({
      animationDuration: 900,
      animationEasing: 'elasticOut' as const,
      grid: { left: 16, right: 36, top: 8, bottom: 8, containLabel: true },
      tooltip: {
        trigger: 'axis' as const,
        axisPointer: { type: 'shadow' as const },
        backgroundColor: 'rgba(17,17,17,0.92)',
        borderWidth: 0,
        padding: [8, 12],
        textStyle: { color: '#fff', fontSize: 13 },
        formatter: (params: Array<{ name: string; value: number }>) => {
          const p = params[0];
          const porcentaje = totalHallazgos ? Math.round((p.value / totalHallazgos) * 100) : 0;
          const clave = ORDEN.find((k) => ESTILO[k].etiqueta === p.name);
          const descripcion = clave ? ESTILO[clave].descripcion : p.name;
          return `<strong>${p.value}</strong> hallazgos · ${descripcion} (${porcentaje}% de los ${totalHallazgos})`;
        },
      },
      xAxis: { type: 'value' as const, show: false },
      yAxis: {
        type: 'category' as const,
        data: ORDEN.map((clave) => ESTILO[clave].etiqueta),
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: { color: colores.texto, fontSize: 12, fontWeight: 500 },
      },
      series: [
        {
          name: 'Hallazgos por tipo',
          type: 'bar' as const,
          barWidth: '55%',
          label: { show: true, position: 'right' as const, fontWeight: 700, fontSize: 13, color: colores.textoFuerte },
          itemStyle: { borderRadius: [0, 8, 8, 0], shadowBlur: 10, shadowColor: 'rgba(11,11,11,0.14)' },
          emphasis: { itemStyle: { shadowBlur: 18, shadowColor: 'rgba(11,11,11,0.30)' } },
          data: ORDEN.map((clave) => ({
            value: conteos[clave],
            itemStyle: {
              color: {
                type: 'linear' as const,
                x: 0,
                y: 0,
                x2: 1,
                y2: 0,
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
          right: 8,
          top: 0,
          style: { text: `de ${totalHallazgos} hallazgos`, fontSize: 12, fill: colores.textoSuave },
        },
      ],
    }),
    [conteos, totalHallazgos, scheme],
  );

  if (isLoading) {
    return <Skeleton active paragraph={{ rows: 4 }} />;
  }

  if (totalHallazgos === 0) {
    return <Empty description="Todavía no hay hallazgos registrados" />;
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
              <th style={{ padding: '6px 8px', fontWeight: 500 }}>Tipo</th>
              <th style={{ padding: '6px 8px', fontWeight: 500 }}>Hallazgos</th>
              <th style={{ padding: '6px 8px', fontWeight: 500 }}>% de los {totalHallazgos}</th>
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
                  {ESTILO[clave].descripcion}
                </td>
                <td style={{ padding: '6px 8px', fontVariantNumeric: 'tabular-nums' }}>{conteos[clave]}</td>
                <td style={{ padding: '6px 8px', fontVariantNumeric: 'tabular-nums' }}>
                  {totalHallazgos ? Math.round((conteos[clave] / totalHallazgos) * 100) : 0}%
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <ReactECharts
          option={opcionGrafica}
          style={{ height: 260, width: '100%' }}
          aria-label={`Hallazgos por tipo, de ${totalHallazgos} hallazgos: ${ORDEN.map((k) => `${ESTILO[k].descripcion} ${conteos[k]}`).join(', ')}`}
        />
      )}
    </div>
  );
}

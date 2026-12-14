import { Empty, Skeleton, Table, Tag } from 'antd';
import { Link } from 'react-router-dom';
import { usePendientesSeguimiento } from '../pendientes';

const COLOR_MODULO: Record<string, string> = {
  Indicadores: 'blue',
  Objetivos: 'purple',
  Riesgos: 'volcano',
};

export function PanelSeguimientosPendientes() {
  const { pendientes, isLoading } = usePendientesSeguimiento();

  const columns = [
    {
      title: 'Módulo',
      dataIndex: 'modulo',
      key: 'modulo',
      width: 120,
      render: (modulo: string) => <Tag color={COLOR_MODULO[modulo]}>{modulo}</Tag>,
    },
    { title: 'Código', dataIndex: 'codigo', key: 'codigo', width: 160 },
    { title: 'Nombre', dataIndex: 'nombre', key: 'nombre' },
    {
      title: 'Periodo pendiente',
      dataIndex: 'periodoFaltante',
      key: 'periodoFaltante',
      width: 220,
      render: (periodo: string, item: { atrasadosAdicionales: number }) => (
        <>
          {periodo}
          {item.atrasadosAdicionales > 0 && (
            <Tag color="red" style={{ marginLeft: 8 }}>
              +{item.atrasadosAdicionales} atrasado{item.atrasadosAdicionales > 1 ? 's' : ''} más
            </Tag>
          )}
        </>
      ),
    },
    {
      title: 'Acciones',
      key: 'acciones',
      width: 110,
      render: (_: unknown, item: { link: string }) => <Link to={item.link}>Ir al módulo</Link>,
    },
  ];

  if (isLoading) {
    return <Skeleton active paragraph={{ rows: 4 }} />;
  }

  if (pendientes.length === 0) {
    return <Empty description="No hay seguimientos pendientes: todos los periodos exigidos están al día." />;
  }

  return (
    <Table
      rowKey="id"
      columns={columns}
      dataSource={pendientes}
      pagination={false}
      size="small"
      locale={{ emptyText: 'No hay seguimientos pendientes.' }}
    />
  );
}

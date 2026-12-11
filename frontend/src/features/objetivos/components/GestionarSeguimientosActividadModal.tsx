import { PaperClipOutlined, PlusOutlined } from '@ant-design/icons';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Button, Modal, Popconfirm, Space, Table, Tag, Typography, message } from 'antd';
import { useState } from 'react';
import { useAuth } from '../../../app/AuthContext';
import { eliminarSeguimientoActividad, fetchSeguimientosActividad } from '../api';
import type { ActividadObjetivo, SeguimientoActividadObjetivo } from '../types';
import { PrevisualizarSoportesModal } from './PrevisualizarSoportesModal';
import { SeguimientoActividadFormModal } from './SeguimientoActividadFormModal';

const COLOR_ESTADO: Record<SeguimientoActividadObjetivo['estado'], string> = {
  PENDIENTE: 'default',
  VENCIDA: 'red',
  COMPLETADA: 'green',
};

const NOMBRE_ESTADO: Record<SeguimientoActividadObjetivo['estado'], string> = {
  PENDIENTE: 'Pendiente',
  VENCIDA: 'Vencida',
  COMPLETADA: 'Completada',
};

interface Props {
  open: boolean;
  actividad: ActividadObjetivo | null;
  onClose: () => void;
}

export function GestionarSeguimientosActividadModal({ open, actividad, onClose }: Props) {
  const { hasPerm } = useAuth();
  const queryClient = useQueryClient();
  const [formAbierto, setFormAbierto] = useState(false);
  const [seguimientoEditando, setSeguimientoEditando] = useState<SeguimientoActividadObjetivo | null>(null);
  const [previsualizarAbierto, setPrevisualizarAbierto] = useState(false);
  const [seguimientoParaPrevisualizar, setSeguimientoParaPrevisualizar] =
    useState<SeguimientoActividadObjetivo | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ['seguimientos-actividad', actividad?.id],
    queryFn: () => fetchSeguimientosActividad(actividad!.id),
    enabled: open && !!actividad,
  });

  const eliminarMutation = useMutation({
    mutationFn: eliminarSeguimientoActividad,
    onSuccess: () => {
      message.success('Seguimiento eliminado.');
      queryClient.invalidateQueries({ queryKey: ['seguimientos-actividad', actividad?.id] });
      queryClient.invalidateQueries({ queryKey: ['actividades'] });
      queryClient.invalidateQueries({ queryKey: ['objetivos'] });
    },
    onError: () => message.error('No se pudo eliminar el seguimiento.'),
  });

  function abrirCrear() {
    setSeguimientoEditando(null);
    setFormAbierto(true);
  }

  function abrirEditar(seguimiento: SeguimientoActividadObjetivo) {
    setSeguimientoEditando(seguimiento);
    setFormAbierto(true);
  }

  function abrirPrevisualizacion(seguimiento: SeguimientoActividadObjetivo) {
    setSeguimientoParaPrevisualizar(seguimiento);
    setPrevisualizarAbierto(true);
  }

  const columns = [
    { title: 'Periodo', dataIndex: 'periodo', key: 'periodo' },
    { title: 'Plazo', dataIndex: 'plazo', key: 'plazo', render: (t: string | null) => t ?? '—' },
    {
      title: 'Estado',
      dataIndex: 'estado',
      key: 'estado',
      render: (estado: SeguimientoActividadObjetivo['estado']) => (
        <Tag color={COLOR_ESTADO[estado]}>{NOMBRE_ESTADO[estado]}</Tag>
      ),
    },
    {
      title: 'Notas',
      dataIndex: 'notas',
      key: 'notas',
      render: (texto: string) =>
        texto ? (
          <Typography.Text ellipsis={{ tooltip: texto }} style={{ maxWidth: 240, display: 'inline-block' }}>
            {texto}
          </Typography.Text>
        ) : (
          '—'
        ),
    },
    {
      title: 'Soportes',
      key: 'soportes',
      render: (_: unknown, seguimiento: SeguimientoActividadObjetivo) =>
        seguimiento.archivos_adjuntos.length > 0 ? (
          <Button
            size="small"
            type="text"
            icon={<PaperClipOutlined />}
            onClick={() => abrirPrevisualizacion(seguimiento)}
          >
            {seguimiento.archivos_adjuntos.length}
          </Button>
        ) : (
          '—'
        ),
    },
    {
      title: 'Acciones',
      key: 'acciones',
      render: (_: unknown, seguimiento: SeguimientoActividadObjetivo) => (
        <Space>
          {hasPerm('objetivos.change_seguimientoactividadobjetivo') && (
            <Button size="small" onClick={() => abrirEditar(seguimiento)}>Editar</Button>
          )}
          {hasPerm('objetivos.delete_seguimientoactividadobjetivo') && (
            <Popconfirm
              title="¿Eliminar este seguimiento?"
              okText="Eliminar"
              okButtonProps={{ danger: true }}
              onConfirm={() => eliminarMutation.mutate(seguimiento.id)}
            >
              <Button size="small" danger>Eliminar</Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
  ];

  return (
    <>
      <Modal
        title={actividad ? `Seguimiento de la actividad — ${actividad.actividad.slice(0, 80)}` : 'Seguimiento de la actividad'}
        open={open}
        onCancel={onClose}
        footer={null}
        width={1000}
        destroyOnHidden
      >
        {hasPerm('objetivos.add_seguimientoactividadobjetivo') && (
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 12 }}>
            <Button type="primary" icon={<PlusOutlined />} onClick={abrirCrear}>
              Agregar seguimiento
            </Button>
          </div>
        )}
        <Table
          rowKey="id"
          loading={isLoading}
          columns={columns}
          dataSource={data?.results ?? []}
          pagination={false}
          locale={{ emptyText: 'Esta actividad aún no tiene seguimiento registrado.' }}
        />
      </Modal>
      <SeguimientoActividadFormModal
        open={formAbierto}
        actividad={actividad}
        seguimiento={seguimientoEditando}
        onClose={() => setFormAbierto(false)}
      />
      <PrevisualizarSoportesModal
        open={previsualizarAbierto}
        titulo={
          seguimientoParaPrevisualizar ? `Soportes — periodo ${seguimientoParaPrevisualizar.periodo}` : 'Soportes'
        }
        archivos={seguimientoParaPrevisualizar?.archivos_adjuntos ?? []}
        onClose={() => setPrevisualizarAbierto(false)}
      />
    </>
  );
}

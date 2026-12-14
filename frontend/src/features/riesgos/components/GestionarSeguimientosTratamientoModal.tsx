import { PaperClipOutlined, PlusOutlined } from '@ant-design/icons';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Button, Modal, Popconfirm, Space, Table, Tag, Typography, message } from 'antd';
import { useState } from 'react';
import { useAuth } from '../../../app/AuthContext';
import { eliminarSeguimientoTratamiento, fetchSeguimientosTratamiento } from '../api';
import { COLOR_NIVEL_RIESGO, NOMBRE_NIVEL_RIESGO, TEXTO_NIVEL_RIESGO } from '../nivelRiesgo';
import type { SeguimientoTratamientoRiesgo, TratamientoRiesgo } from '../types';
import { PrevisualizarEvidenciasModal } from './PrevisualizarEvidenciasModal';
import { SeguimientoTratamientoFormModal } from './SeguimientoTratamientoFormModal';

const COLOR_ESTADO: Record<SeguimientoTratamientoRiesgo['estado'], string> = {
  PENDIENTE: 'default',
  VENCIDO: 'red',
  COMPLETADO: 'green',
};

const NOMBRE_ESTADO: Record<SeguimientoTratamientoRiesgo['estado'], string> = {
  PENDIENTE: 'Pendiente',
  VENCIDO: 'Vencido',
  COMPLETADO: 'Completado',
};

const NOMBRE_OPCION: Record<TratamientoRiesgo['opcion'], string> = {
  MITIGAR: 'Mitigar',
  TRANSFERIR: 'Transferir',
  EVITAR: 'Evitar',
  ACEPTAR: 'Aceptar',
};

interface Props {
  open: boolean;
  tratamiento: TratamientoRiesgo | null;
  onClose: () => void;
}

export function GestionarSeguimientosTratamientoModal({ open, tratamiento, onClose }: Props) {
  const { hasPerm } = useAuth();
  const queryClient = useQueryClient();
  const [formAbierto, setFormAbierto] = useState(false);
  const [seguimientoEditando, setSeguimientoEditando] = useState<SeguimientoTratamientoRiesgo | null>(null);
  const [previsualizarAbierto, setPrevisualizarAbierto] = useState(false);
  const [seguimientoParaPrevisualizar, setSeguimientoParaPrevisualizar] =
    useState<SeguimientoTratamientoRiesgo | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ['seguimientos-tratamiento', tratamiento?.id],
    queryFn: () => fetchSeguimientosTratamiento(tratamiento!.id),
    enabled: open && !!tratamiento,
  });

  const eliminarMutation = useMutation({
    mutationFn: eliminarSeguimientoTratamiento,
    onSuccess: () => {
      message.success('Seguimiento eliminado.');
      queryClient.invalidateQueries({ queryKey: ['seguimientos-tratamiento', tratamiento?.id] });
      queryClient.invalidateQueries({ queryKey: ['tratamientos'] });
      queryClient.invalidateQueries({ queryKey: ['riesgos'] });
    },
    onError: () => message.error('No se pudo eliminar el seguimiento.'),
  });

  function abrirCrear() {
    setSeguimientoEditando(null);
    setFormAbierto(true);
  }

  function abrirEditar(seguimiento: SeguimientoTratamientoRiesgo) {
    setSeguimientoEditando(seguimiento);
    setFormAbierto(true);
  }

  function abrirPrevisualizacion(seguimiento: SeguimientoTratamientoRiesgo) {
    setSeguimientoParaPrevisualizar(seguimiento);
    setPrevisualizarAbierto(true);
  }

  const columns = [
    { title: 'Periodo', dataIndex: 'periodo', key: 'periodo', width: 90 },
    { title: 'Plazo', dataIndex: 'plazo', key: 'plazo', width: 110, render: (t: string | null) => t ?? '—' },
    {
      title: 'Nivel residual',
      dataIndex: 'nivel_de_riesgo_residual',
      key: 'nivel_de_riesgo_residual',
      width: 130,
      render: (nivel: SeguimientoTratamientoRiesgo['nivel_de_riesgo_residual']) =>
        nivel ? (
          <Tag color={COLOR_NIVEL_RIESGO[nivel]} style={{ color: TEXTO_NIVEL_RIESGO[nivel], borderColor: 'transparent' }}>
            {NOMBRE_NIVEL_RIESGO[nivel]}
          </Tag>
        ) : (
          '—'
        ),
    },
    {
      title: 'Estado',
      dataIndex: 'estado',
      key: 'estado',
      width: 110,
      render: (estado: SeguimientoTratamientoRiesgo['estado']) => (
        <Tag color={COLOR_ESTADO[estado]}>{NOMBRE_ESTADO[estado]}</Tag>
      ),
    },
    {
      title: 'Notas',
      dataIndex: 'notas',
      key: 'notas',
      render: (texto: string) =>
        texto ? (
          <Typography.Text ellipsis={{ tooltip: texto }} style={{ maxWidth: 220, display: 'inline-block' }}>
            {texto}
          </Typography.Text>
        ) : (
          '—'
        ),
    },
    {
      title: 'Evidencias',
      key: 'evidencias',
      width: 110,
      render: (_: unknown, seguimiento: SeguimientoTratamientoRiesgo) =>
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
      width: 140,
      render: (_: unknown, seguimiento: SeguimientoTratamientoRiesgo) => (
        <Space>
          {hasPerm('riesgos.change_seguimientotratamientoriesgo') && (
            <Button size="small" onClick={() => abrirEditar(seguimiento)}>Editar</Button>
          )}
          {hasPerm('riesgos.delete_seguimientotratamientoriesgo') && (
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
        title={
          tratamiento
            ? `Seguimiento del tratamiento — ${NOMBRE_OPCION[tratamiento.opcion]}`
            : 'Seguimiento del tratamiento'
        }
        open={open}
        onCancel={onClose}
        footer={null}
        width={1200}
        destroyOnHidden
      >
        {hasPerm('riesgos.add_seguimientotratamientoriesgo') && (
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
          scroll={{ x: 900 }}
          locale={{ emptyText: 'Este tratamiento aún no tiene seguimiento registrado.' }}
        />
      </Modal>
      <SeguimientoTratamientoFormModal
        open={formAbierto}
        tratamiento={tratamiento}
        seguimiento={seguimientoEditando}
        onClose={() => setFormAbierto(false)}
      />
      <PrevisualizarEvidenciasModal
        open={previsualizarAbierto}
        titulo={
          seguimientoParaPrevisualizar ? `Evidencias — periodo ${seguimientoParaPrevisualizar.periodo}` : 'Evidencias'
        }
        archivos={seguimientoParaPrevisualizar?.archivos_adjuntos ?? []}
        onClose={() => setPrevisualizarAbierto(false)}
      />
    </>
  );
}

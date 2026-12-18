import { DownloadOutlined, PlusOutlined, SearchOutlined, UploadOutlined } from '@ant-design/icons';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Button, Card, DatePicker, Empty, Input, Modal, Popconfirm, Space, Switch, Table, Tag, Typography, message } from 'antd';
import dayjs, { type Dayjs } from 'dayjs';
import { useMemo, useState } from 'react';
import { useAuth } from '../../../app/AuthContext';
import { normalizarTexto } from '../../../shared/utils/normalizarTexto';
import { EmpleadoFormModal } from '../components/EmpleadoFormModal';
import { ImportarEmpleadosModal } from '../components/ImportarEmpleadosModal';
import { actualizarEmpleado, descargarPlantillaEmpleados, eliminarEmpleado, fetchEmpleados } from '../api';
import type { Empleado } from '../types';

export function EmpleadosPage() {
  const { hasPerm } = useAuth();
  const queryClient = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ['empleados'], queryFn: fetchEmpleados });
  const [modalAbierto, setModalAbierto] = useState(false);
  const [modalImportarAbierto, setModalImportarAbierto] = useState(false);
  const [empleadoEditando, setEmpleadoEditando] = useState<Empleado | null>(null);
  const [busqueda, setBusqueda] = useState('');
  const [empleadoInactivando, setEmpleadoInactivando] = useState<Empleado | null>(null);
  const [fechaInactivo, setFechaInactivo] = useState<Dayjs | null>(dayjs());

  const empleados = data?.results ?? [];
  const totalInactivos = useMemo(() => empleados.filter((e) => !e.activo).length, [empleados]);
  const empleadosFiltrados = useMemo(() => {
    const termino = normalizarTexto(busqueda.trim());
    if (!termino) return empleados;
    return empleados.filter((e) => {
      const campos = [e.nombre_completo, e.cargo, e.correo];
      return campos.some((campo) => campo && normalizarTexto(campo).includes(termino));
    });
  }, [empleados, busqueda]);

  const eliminarMutation = useMutation({
    mutationFn: eliminarEmpleado,
    onSuccess: () => {
      message.success('Empleado eliminado.');
      queryClient.invalidateQueries({ queryKey: ['empleados'] });
    },
    onError: () => message.error('No se pudo eliminar: puede estar referenciado en otro módulo (ej. una revisión).'),
  });

  const cambiarActivoMutation = useMutation({
    mutationFn: ({
      empleado,
      activo,
      fecha_inactivo,
    }: {
      empleado: Empleado;
      activo: boolean;
      fecha_inactivo?: string | null;
    }) =>
      actualizarEmpleado(empleado.id, {
        nombre_completo: empleado.nombre_completo,
        cargo: empleado.cargo,
        correo: empleado.correo,
        activo,
        fecha_inactivo,
      }),
    onSuccess: (_, { activo }) => {
      message.success(activo ? 'Empleado marcado como activo.' : 'Empleado marcado como inactivo.');
      queryClient.invalidateQueries({ queryKey: ['empleados'] });
    },
    onError: () => message.error('No se pudo actualizar el estado del empleado.'),
  });

  function abrirMarcarInactivo(empleado: Empleado) {
    setEmpleadoInactivando(empleado);
    setFechaInactivo(dayjs());
  }

  function confirmarMarcarInactivo() {
    if (!empleadoInactivando) return;
    cambiarActivoMutation.mutate(
      {
        empleado: empleadoInactivando,
        activo: false,
        fecha_inactivo: fechaInactivo ? fechaInactivo.format('YYYY-MM-DD') : null,
      },
      { onSuccess: () => setEmpleadoInactivando(null) },
    );
  }

  function abrirCrear() {
    setEmpleadoEditando(null);
    setModalAbierto(true);
  }

  async function descargarPlantilla() {
    try {
      await descargarPlantillaEmpleados();
    } catch {
      message.error('No se pudo descargar la plantilla.');
    }
  }

  function abrirEditar(empleado: Empleado) {
    setEmpleadoEditando(empleado);
    setModalAbierto(true);
  }

  const columns = [
    { title: 'Nombre completo', dataIndex: 'nombre_completo', key: 'nombre_completo' },
    { title: 'Cargo', dataIndex: 'cargo', key: 'cargo', render: (c: string) => c || '—' },
    { title: 'Correo', dataIndex: 'correo', key: 'correo', render: (c: string) => c || '—' },
    {
      title: 'Tiene cuenta de acceso',
      dataIndex: 'tiene_usuario',
      key: 'tiene_usuario',
      render: (tiene: boolean) => (tiene ? <Tag color="blue">Sí</Tag> : <Tag color="default">No</Tag>),
    },
    {
      title: 'Activo en la entidad',
      dataIndex: 'activo',
      key: 'activo',
      render: (activo: boolean, empleado: Empleado) =>
        hasPerm('accounts.change_empleado') ? (
          activo ? (
            <Switch
              checked
              checkedChildren="Sí"
              unCheckedChildren="No"
              loading={cambiarActivoMutation.isPending}
              onChange={() => abrirMarcarInactivo(empleado)}
            />
          ) : (
            <Popconfirm
              title="¿Marcar como activo de nuevo?"
              okText="Marcar activo"
              onConfirm={() => cambiarActivoMutation.mutate({ empleado, activo: true })}
            >
              <Switch checked={false} checkedChildren="Sí" unCheckedChildren="No" loading={cambiarActivoMutation.isPending} />
            </Popconfirm>
          )
        ) : activo ? (
          <Tag color="green">Sí</Tag>
        ) : (
          <Tag color="red">No</Tag>
        ),
    },
    {
      title: 'Fecha de inactivación',
      dataIndex: 'fecha_inactivo',
      key: 'fecha_inactivo',
      render: (fecha: string | null) => fecha ?? '—',
    },
    {
      title: 'Acciones',
      key: 'acciones',
      render: (_: unknown, empleado: Empleado) => (
        <Space>
          {hasPerm('accounts.change_empleado') && (
            <Button size="small" onClick={() => abrirEditar(empleado)}>Editar</Button>
          )}
          {hasPerm('accounts.delete_empleado') && !empleado.tiene_usuario && (
            <Popconfirm
              title="¿Eliminar este empleado?"
              okText="Eliminar"
              okButtonProps={{ danger: true }}
              onConfirm={() => eliminarMutation.mutate(empleado.id)}
            >
              <Button size="small" danger>Eliminar</Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
  ];

  return (
    <Card
      title={
        <Space>
          Empleados
          <Tag>{empleados.length} en total</Tag>
          {totalInactivos > 0 && <Tag color="red">{totalInactivos} inactivo{totalInactivos === 1 ? '' : 's'}</Tag>}
        </Space>
      }
      extra={
        <Space wrap>
          <Button icon={<DownloadOutlined />} onClick={descargarPlantilla}>Plantilla</Button>
          {hasPerm('accounts.add_empleado') && (
            <Button icon={<UploadOutlined />} onClick={() => setModalImportarAbierto(true)}>
              Importar
            </Button>
          )}
          {hasPerm('accounts.add_empleado') && (
            <Button type="primary" icon={<PlusOutlined />} onClick={abrirCrear}>Nuevo empleado</Button>
          )}
        </Space>
      }
    >
      <Typography.Paragraph type="secondary">
        Directorio de personas de la organización, para poder nombrarlas como
        responsable/revisor/asistente en cualquier módulo sin necesidad de crearles una
        cuenta de acceso al sistema. Cada usuario del sistema ya tiene su propio registro
        aquí automáticamente.
      </Typography.Paragraph>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
        <Input
          allowClear
          prefix={<SearchOutlined style={{ color: '#898781' }} />}
          placeholder="Buscar por nombre, cargo o correo..."
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
          style={{ maxWidth: 420 }}
        />
        {busqueda && (
          <Typography.Text type="secondary">
            {empleadosFiltrados.length} de {empleados.length} empleados
          </Typography.Text>
        )}
      </div>
      <Table
        rowKey="id"
        loading={isLoading}
        columns={columns}
        dataSource={empleadosFiltrados}
        pagination={false}
        locale={{
          emptyText: busqueda ? <Empty description={`Ningún empleado coincide con "${busqueda}".`} /> : undefined,
        }}
      />
      <EmpleadoFormModal open={modalAbierto} empleado={empleadoEditando} onClose={() => setModalAbierto(false)} />
      <ImportarEmpleadosModal open={modalImportarAbierto} onClose={() => setModalImportarAbierto(false)} />
      <Modal
        title="Marcar empleado como inactivo"
        open={empleadoInactivando !== null}
        onCancel={() => setEmpleadoInactivando(null)}
        onOk={confirmarMarcarInactivo}
        confirmLoading={cambiarActivoMutation.isPending}
        okText="Marcar inactivo"
        okButtonProps={{ danger: true }}
      >
        <Typography.Paragraph>
          <strong>{empleadoInactivando?.nombre_completo}</strong> seguirá apareciendo en los
          registros donde ya esté asignado, pero no se podrá elegir en asignaciones nuevas.
        </Typography.Paragraph>
        <Typography.Text>Fecha de inactivación</Typography.Text>
        <DatePicker
          value={fechaInactivo}
          onChange={setFechaInactivo}
          format="YYYY-MM-DD"
          style={{ width: '100%', marginTop: 8 }}
        />
      </Modal>
    </Card>
  );
}

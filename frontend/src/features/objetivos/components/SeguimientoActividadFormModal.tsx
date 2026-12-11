import { DeleteOutlined, PaperClipOutlined, UploadOutlined } from '@ant-design/icons';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Button, DatePicker, Form, Input, InputNumber, Modal, Popconfirm, Select, Typography, Upload, message } from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { descargarArchivo, nombreDeArchivo } from '../../../shared/api/descargarArchivo';
import {
  actualizarSeguimientoActividad,
  crearSeguimientoActividad,
  eliminarArchivoActividad,
  subirArchivoActividad,
} from '../api';
import { construirPeriodo, etiquetaSubperiodo, opcionesSubperiodo, parsearPeriodo } from '../periodos';
import type { ActividadObjetivo, ArchivoAdjuntoActividad, SeguimientoActividadObjetivo } from '../types';

interface FormValues {
  anio: number;
  subperiodo: string | null;
  plazo: dayjs.Dayjs | null;
  notas: string;
}

interface Props {
  open: boolean;
  actividad: ActividadObjetivo | null;
  seguimiento: SeguimientoActividadObjetivo | null;
  onClose: () => void;
}

export function SeguimientoActividadFormModal({ open, actividad, seguimiento, onClose }: Props) {
  const [form] = Form.useForm<FormValues>();
  const [archivosNuevos, setArchivosNuevos] = useState<File[]>([]);
  const [archivosExistentes, setArchivosExistentes] = useState<ArchivoAdjuntoActividad[]>([]);
  const queryClient = useQueryClient();
  const periodo = actividad?.periodo ?? '';
  const esAnual = periodo === 'ANUAL' || periodo === '';

  useEffect(() => {
    if (!open || !actividad) return;
    form.resetFields();
    setArchivosNuevos([]);
    setArchivosExistentes(seguimiento?.archivos_adjuntos ?? []);
    const anioActual = dayjs().year();
    if (seguimiento) {
      const { anio, subperiodo } = parsearPeriodo(periodo, seguimiento.periodo, anioActual);
      form.setFieldsValue({
        anio,
        subperiodo,
        plazo: seguimiento.plazo ? dayjs(seguimiento.plazo) : null,
        notas: seguimiento.notas,
      });
    } else {
      const opciones = opcionesSubperiodo(periodo);
      form.setFieldsValue({ anio: anioActual, subperiodo: opciones[0]?.value ?? null, plazo: null, notas: '' });
    }
  }, [open, actividad, seguimiento, form, periodo]);

  const invalidar = () => {
    queryClient.invalidateQueries({ queryKey: ['seguimientos-actividad', actividad?.id] });
    queryClient.invalidateQueries({ queryKey: ['actividades'] });
    queryClient.invalidateQueries({ queryKey: ['objetivos'] });
  };

  const eliminarArchivoMutation = useMutation({
    mutationFn: eliminarArchivoActividad,
    onSuccess: (_, archivoId) => {
      message.success('Archivo eliminado.');
      setArchivosExistentes((previos) => previos.filter((a) => a.id !== archivoId));
      invalidar();
    },
    onError: () => message.error('No se pudo eliminar el archivo.'),
  });

  const mutation = useMutation({
    mutationFn: async (values: FormValues) => {
      if (!actividad) throw new Error('Falta la actividad');
      const payload = {
        actividad: actividad.id,
        periodo: construirPeriodo(periodo, values.anio, values.subperiodo),
        plazo: values.plazo ? values.plazo.format('YYYY-MM-DD') : null,
        notas: values.notas ?? '',
      };
      const guardado = seguimiento
        ? await actualizarSeguimientoActividad(seguimiento.id, payload)
        : await crearSeguimientoActividad(payload);
      for (const archivo of archivosNuevos) {
        await subirArchivoActividad(guardado.id, archivo);
      }
      return guardado;
    },
    onSuccess: () => {
      message.success(seguimiento ? 'Seguimiento actualizado.' : 'Seguimiento creado.');
      invalidar();
      onClose();
    },
    onError: () => message.error('No se pudo guardar el seguimiento. Revisa los datos e intenta de nuevo.'),
  });

  return (
    <Modal
      title={seguimiento ? 'Editar seguimiento' : 'Nuevo seguimiento'}
      open={open}
      onCancel={onClose}
      onOk={() => form.submit()}
      confirmLoading={mutation.isPending}
      destroyOnHidden
      width={620}
    >
      <Form form={form} layout="vertical" onFinish={(values) => mutation.mutate(values)}>
        <div style={{ display: 'flex', gap: 12 }}>
          <Form.Item
            name="anio"
            label="Año"
            style={{ width: esAnual ? '100%' : 140 }}
            rules={[{ required: true, message: 'Ingresa el año' }]}
          >
            <InputNumber style={{ width: '100%' }} min={2000} max={2100} />
          </Form.Item>
          {!esAnual && (
            <Form.Item
              name="subperiodo"
              label={etiquetaSubperiodo(periodo)}
              style={{ flex: 1 }}
              rules={[{ required: true, message: 'Selecciona el periodo' }]}
            >
              <Select options={opcionesSubperiodo(periodo)} />
            </Form.Item>
          )}
        </div>
        <Form.Item name="plazo" label="Plazo">
          <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />
        </Form.Item>
        <Form.Item name="notas" label="Notas">
          <Input.TextArea rows={3} />
        </Form.Item>
        <Form.Item label="Soportes">
          {archivosExistentes.length > 0 && (
            <ul style={{ listStyle: 'none', padding: 0, marginBottom: 8 }}>
              {archivosExistentes.map((archivo) => (
                <li key={archivo.id} style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                  <PaperClipOutlined />
                  <Typography.Link
                    style={{ flex: 1 }}
                    onClick={() =>
                      descargarArchivo(
                        `/archivos-adjuntos-actividad/${archivo.id}/descargar/`,
                        nombreDeArchivo(archivo.archivo),
                      )
                    }
                  >
                    {nombreDeArchivo(archivo.archivo)}
                  </Typography.Link>
                  <Popconfirm
                    title="¿Eliminar este archivo?"
                    okText="Eliminar"
                    okButtonProps={{ danger: true }}
                    onConfirm={() => eliminarArchivoMutation.mutate(archivo.id)}
                  >
                    <Button size="small" danger type="text" icon={<DeleteOutlined />} />
                  </Popconfirm>
                </li>
              ))}
            </ul>
          )}
          <Upload
            multiple
            beforeUpload={(file) => {
              setArchivosNuevos((previos) => [...previos, file]);
              return false;
            }}
            onRemove={(file) => {
              setArchivosNuevos((previos) => previos.filter((a) => a.name !== file.name));
            }}
            fileList={archivosNuevos.map((a, i) => ({ uid: String(i), name: a.name, status: 'done' as const }))}
          >
            <Button icon={<UploadOutlined />}>Agregar archivos</Button>
          </Upload>
        </Form.Item>
      </Form>
    </Modal>
  );
}

import { DeleteOutlined, PaperClipOutlined, UploadOutlined } from '@ant-design/icons';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Button,
  DatePicker,
  Form,
  Input,
  InputNumber,
  Modal,
  Popconfirm,
  Select,
  Tag,
  Typography,
  Upload,
  message,
} from 'antd';
import dayjs from 'dayjs';
import { useEffect, useState } from 'react';
import { descargarArchivo, nombreDeArchivo } from '../../../shared/api/descargarArchivo';
import {
  actualizarSeguimientoTratamiento,
  crearSeguimientoTratamiento,
  eliminarArchivoTratamiento,
  subirArchivoTratamiento,
} from '../api';
import { ESCALA_IMPACTO, ESCALA_PROBABILIDAD, opcionesEscala } from '../escalasRiesgo';
import { calcularNivelDeRiesgo, COLOR_NIVEL_RIESGO, NOMBRE_NIVEL_RIESGO, TEXTO_NIVEL_RIESGO } from '../nivelRiesgo';
import { construirPeriodo, etiquetaSubperiodo, opcionesSubperiodo, parsearPeriodo } from '../periodos';
import type { ArchivoAdjuntoTratamiento, SeguimientoTratamientoRiesgo, TratamientoRiesgo } from '../types';

interface FormValues {
  anio: number;
  subperiodo: string | null;
  plazo: dayjs.Dayjs | null;
  fecha_cierre: dayjs.Dayjs | null;
  notas: string;
  probabilidad_residual: number | null;
  impacto_residual: number | null;
}

interface Props {
  open: boolean;
  tratamiento: TratamientoRiesgo | null;
  seguimiento: SeguimientoTratamientoRiesgo | null;
  onClose: () => void;
}

export function SeguimientoTratamientoFormModal({ open, tratamiento, seguimiento, onClose }: Props) {
  const [form] = Form.useForm<FormValues>();
  const [archivosNuevos, setArchivosNuevos] = useState<File[]>([]);
  const [archivosExistentes, setArchivosExistentes] = useState<ArchivoAdjuntoTratamiento[]>([]);
  const queryClient = useQueryClient();
  const frecuencia = tratamiento?.frecuencia ?? '';
  const esAnual = frecuencia === 'ANUAL' || frecuencia === '';

  const probabilidadResidual = Form.useWatch('probabilidad_residual', form);
  const impactoResidual = Form.useWatch('impacto_residual', form);
  const riesgoResidual =
    probabilidadResidual && impactoResidual ? probabilidadResidual * impactoResidual : null;
  const nivelDeRiesgoResidual =
    probabilidadResidual && impactoResidual ? calcularNivelDeRiesgo(probabilidadResidual, impactoResidual) : null;

  useEffect(() => {
    if (!open || !tratamiento) return;
    form.resetFields();
    setArchivosNuevos([]);
    setArchivosExistentes(seguimiento?.archivos_adjuntos ?? []);
    const anioActual = dayjs().year();
    if (seguimiento) {
      const { anio, subperiodo } = parsearPeriodo(frecuencia, seguimiento.periodo, anioActual);
      form.setFieldsValue({
        anio,
        subperiodo,
        plazo: seguimiento.plazo ? dayjs(seguimiento.plazo) : null,
        fecha_cierre: seguimiento.fecha_cierre ? dayjs(seguimiento.fecha_cierre) : null,
        notas: seguimiento.notas,
        probabilidad_residual: seguimiento.probabilidad_residual,
        impacto_residual: seguimiento.impacto_residual,
      });
    } else {
      const opciones = opcionesSubperiodo(frecuencia);
      form.setFieldsValue({
        anio: anioActual,
        subperiodo: opciones[0]?.value ?? null,
        plazo: null,
        fecha_cierre: null,
        notas: '',
      });
    }
  }, [open, tratamiento, seguimiento, form, frecuencia]);

  const invalidar = () => {
    queryClient.invalidateQueries({ queryKey: ['seguimientos-tratamiento', tratamiento?.id] });
    queryClient.invalidateQueries({ queryKey: ['tratamientos'] });
    queryClient.invalidateQueries({ queryKey: ['riesgos'] });
  };

  const eliminarArchivoMutation = useMutation({
    mutationFn: eliminarArchivoTratamiento,
    onSuccess: (_, archivoId) => {
      message.success('Archivo eliminado.');
      setArchivosExistentes((previos) => previos.filter((a) => a.id !== archivoId));
      invalidar();
    },
    onError: () => message.error('No se pudo eliminar el archivo.'),
  });

  const mutation = useMutation({
    mutationFn: async (values: FormValues) => {
      if (!tratamiento) throw new Error('Falta el tratamiento');
      const payload = {
        tratamiento: tratamiento.id,
        periodo: construirPeriodo(frecuencia, values.anio, values.subperiodo),
        plazo: values.plazo ? values.plazo.format('YYYY-MM-DD') : null,
        fecha_cierre: values.fecha_cierre ? values.fecha_cierre.format('YYYY-MM-DD') : null,
        notas: values.notas ?? '',
        probabilidad_residual: values.probabilidad_residual ?? null,
        impacto_residual: values.impacto_residual ?? null,
      };
      const guardado = seguimiento
        ? await actualizarSeguimientoTratamiento(seguimiento.id, payload)
        : await crearSeguimientoTratamiento(payload);
      for (const archivo of archivosNuevos) {
        await subirArchivoTratamiento(guardado.id, archivo);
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
      width={680}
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
              label={etiquetaSubperiodo(frecuencia)}
              style={{ flex: 1 }}
              rules={[{ required: true, message: 'Selecciona el periodo' }]}
            >
              <Select options={opcionesSubperiodo(frecuencia)} />
            </Form.Item>
          )}
        </div>
        <div style={{ display: 'flex', gap: 12 }}>
          <Form.Item name="plazo" label="Fecha límite (plazo)" style={{ flex: 1 }}>
            <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />
          </Form.Item>
          <Form.Item name="fecha_cierre" label="Fecha de seguimiento" style={{ flex: 1 }}>
            <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />
          </Form.Item>
        </div>
        <Form.Item name="notas" label="Notas">
          <Input.TextArea rows={2} />
        </Form.Item>
        <div style={{ display: 'flex', gap: 12 }}>
          <Form.Item name="probabilidad_residual" label="Probabilidad residual" style={{ flex: 1 }}>
            <Select allowClear options={opcionesEscala(ESCALA_PROBABILIDAD)} />
          </Form.Item>
          <Form.Item name="impacto_residual" label="Impacto residual" style={{ flex: 1 }}>
            <Select allowClear options={opcionesEscala(ESCALA_IMPACTO)} />
          </Form.Item>
        </div>
        {riesgoResidual !== null && nivelDeRiesgoResidual && (
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              background: '#f0f2f5',
              border: '1px solid #d9d9d9',
              borderRadius: 4,
              padding: '8px 12px',
              marginBottom: 16,
              flexWrap: 'wrap',
              gap: 8,
            }}
          >
            <Typography.Text>
              Riesgo residual (probabilidad × impacto): <Typography.Text strong>{riesgoResidual}</Typography.Text>
            </Typography.Text>
            <Typography.Text>
              Nivel de riesgo residual:{' '}
              <Tag
                color={COLOR_NIVEL_RIESGO[nivelDeRiesgoResidual]}
                style={{ color: TEXTO_NIVEL_RIESGO[nivelDeRiesgoResidual], borderColor: 'transparent' }}
              >
                {NOMBRE_NIVEL_RIESGO[nivelDeRiesgoResidual]}
              </Tag>
            </Typography.Text>
          </div>
        )}
        <Form.Item label="Adjuntar evidencias">
          {archivosExistentes.length > 0 && (
            <ul style={{ listStyle: 'none', padding: 0, marginBottom: 8 }}>
              {archivosExistentes.map((archivo) => (
                <li key={archivo.id} style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                  <PaperClipOutlined />
                  <Typography.Link
                    style={{ flex: 1 }}
                    onClick={() =>
                      descargarArchivo(
                        `/archivos-adjuntos-tratamiento/${archivo.id}/descargar/`,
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

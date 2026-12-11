import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Form, Input, Modal, Select, message } from 'antd';
import { useEffect } from 'react';
import { actualizarActividad, crearActividad } from '../api';
import type { ActividadObjetivo, ActividadObjetivoInput, Objetivo } from '../types';

const OPCIONES_PERIODO = [
  { value: 'MENSUAL', label: 'Mensual' },
  { value: 'TRIMESTRAL', label: 'Trimestral' },
  { value: 'SEMESTRAL', label: 'Semestral' },
  { value: 'ANUAL', label: 'Anual' },
];

type FormValues = Omit<ActividadObjetivoInput, 'objetivo'>;

interface Props {
  open: boolean;
  objetivo: Objetivo | null;
  actividad: ActividadObjetivo | null;
  onClose: () => void;
}

export function ActividadFormModal({ open, objetivo, actividad, onClose }: Props) {
  const [form] = Form.useForm<FormValues>();
  const queryClient = useQueryClient();

  useEffect(() => {
    if (!open) return;
    form.resetFields();
    if (actividad) {
      form.setFieldsValue({
        actividad: actividad.actividad,
        responsables: actividad.responsables,
        recursos: actividad.recursos,
        periodo: actividad.periodo,
      });
    }
  }, [open, actividad, form]);

  const mutation = useMutation({
    mutationFn: (values: FormValues) => {
      if (!objetivo) throw new Error('Falta el objetivo');
      const payload: ActividadObjetivoInput = { ...values, objetivo: objetivo.id };
      return actividad ? actualizarActividad(actividad.id, payload) : crearActividad(payload);
    },
    onSuccess: () => {
      message.success(actividad ? 'Actividad actualizada.' : 'Actividad creada.');
      queryClient.invalidateQueries({ queryKey: ['actividades', objetivo?.id] });
      queryClient.invalidateQueries({ queryKey: ['objetivos'] });
      onClose();
    },
    onError: () => message.error('No se pudo guardar la actividad. Revisa los datos e intenta de nuevo.'),
  });

  return (
    <Modal
      title={actividad ? 'Editar actividad' : 'Nueva actividad'}
      open={open}
      onCancel={onClose}
      onOk={() => form.submit()}
      confirmLoading={mutation.isPending}
      destroyOnHidden
      width={600}
    >
      <Form form={form} layout="vertical" onFinish={(values) => mutation.mutate(values)}>
        <Form.Item
          name="actividad"
          label="Actividad"
          rules={[{ required: true, message: 'Ingresa la actividad' }]}
        >
          <Input.TextArea rows={3} />
        </Form.Item>
        <Form.Item name="responsables" label="Responsables">
          <Input.TextArea rows={2} />
        </Form.Item>
        <Form.Item name="recursos" label="Recursos">
          <Input.TextArea rows={2} />
        </Form.Item>
        <Form.Item
          name="periodo"
          label="Periodo"
          tooltip="Cada cuánto se repite esta actividad en el año. El seguimiento (con sus soportes) se registra aparte, una vez por cada ocurrencia."
        >
          <Select allowClear options={OPCIONES_PERIODO} />
        </Form.Item>
      </Form>
    </Modal>
  );
}

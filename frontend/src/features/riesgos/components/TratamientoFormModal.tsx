import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Form, Input, Modal, Select, message } from 'antd';
import { useEffect } from 'react';
import { fetchEmpleados } from '../../accounts/api';
import { construirOpcionesEmpleados } from '../../../shared/utils/opcionesEmpleados';
import { actualizarTratamiento, crearTratamiento } from '../api';
import type { Riesgo, TratamientoRiesgo, TratamientoRiesgoInput } from '../types';

const OPCIONES_OPCION = [
  { value: 'MITIGAR', label: 'Mitigar' },
  { value: 'TRANSFERIR', label: 'Transferir' },
  { value: 'EVITAR', label: 'Evitar' },
  { value: 'ACEPTAR', label: 'Aceptar' },
];

const OPCIONES_FRECUENCIA = [
  { value: 'MENSUAL', label: 'Mensual' },
  { value: 'TRIMESTRAL', label: 'Trimestral' },
  { value: 'SEMESTRAL', label: 'Semestral' },
  { value: 'ANUAL', label: 'Anual' },
];

type FormValues = Omit<TratamientoRiesgoInput, 'riesgo'>;

interface Props {
  open: boolean;
  riesgo: Riesgo | null;
  tratamiento: TratamientoRiesgo | null;
  onClose: () => void;
}

export function TratamientoFormModal({ open, riesgo, tratamiento, onClose }: Props) {
  const [form] = Form.useForm<FormValues>();
  const queryClient = useQueryClient();

  const { data: empleados } = useQuery({ queryKey: ['empleados'], queryFn: fetchEmpleados, enabled: open });
  const opcionesEmpleados = construirOpcionesEmpleados(empleados?.results, tratamiento?.responsables);

  useEffect(() => {
    if (!open) return;
    form.resetFields();
    if (tratamiento) {
      form.setFieldsValue({
        opcion: tratamiento.opcion,
        accion_mitigacion: tratamiento.accion_mitigacion,
        recursos_necesarios: tratamiento.recursos_necesarios,
        responsables: tratamiento.responsables,
        evidencias_esperadas: tratamiento.evidencias_esperadas,
        frecuencia: tratamiento.frecuencia,
      });
    } else {
      form.setFieldsValue({ opcion: 'MITIGAR', responsables: [] });
    }
  }, [open, tratamiento, form]);

  const mutation = useMutation({
    mutationFn: (values: FormValues) => {
      if (!riesgo) throw new Error('Falta el riesgo');
      const payload: TratamientoRiesgoInput = { ...values, riesgo: riesgo.id };
      return tratamiento ? actualizarTratamiento(tratamiento.id, payload) : crearTratamiento(payload);
    },
    onSuccess: () => {
      message.success(tratamiento ? 'Tratamiento actualizado.' : 'Tratamiento creado.');
      queryClient.invalidateQueries({ queryKey: ['tratamientos', riesgo?.id] });
      queryClient.invalidateQueries({ queryKey: ['riesgos'] });
      onClose();
    },
    onError: () => message.error('No se pudo guardar el tratamiento. Revisa los datos e intenta de nuevo.'),
  });

  return (
    <Modal
      title={tratamiento ? 'Editar tratamiento' : 'Nuevo tratamiento'}
      open={open}
      onCancel={onClose}
      onOk={() => form.submit()}
      confirmLoading={mutation.isPending}
      destroyOnHidden
      width={600}
    >
      <Form form={form} layout="vertical" onFinish={(values) => mutation.mutate(values)}>
        <Form.Item
          name="opcion"
          label="Opción de tratamiento"
          rules={[{ required: true, message: 'Selecciona una opción' }]}
        >
          <Select options={OPCIONES_OPCION} />
        </Form.Item>
        <Form.Item name="accion_mitigacion" label="Acción de mitigación">
          <Input.TextArea rows={2} />
        </Form.Item>
        <Form.Item name="recursos_necesarios" label="Recursos necesarios">
          <Input.TextArea rows={2} />
        </Form.Item>
        <Form.Item
          name="responsables"
          label="Responsables"
          rules={[{ required: true, message: 'Selecciona al menos un responsable' }]}
        >
          <Select mode="multiple" showSearch optionFilterProp="label" options={opcionesEmpleados} />
        </Form.Item>
        <Form.Item name="evidencias_esperadas" label="Evidencias esperadas">
          <Input.TextArea rows={2} />
        </Form.Item>
        <Form.Item
          name="frecuencia"
          label="Frecuencia de seguimiento"
          tooltip="Cada cuánto se le hace seguimiento a este tratamiento. Cada revisión (con su propio plazo, evidencia y reevaluación del riesgo residual) se registra aparte, una vez por cada ocurrencia."
        >
          <Select allowClear options={OPCIONES_FRECUENCIA} />
        </Form.Item>
      </Form>
    </Modal>
  );
}

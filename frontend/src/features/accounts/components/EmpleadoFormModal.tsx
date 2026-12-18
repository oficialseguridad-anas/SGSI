import { useMutation, useQueryClient } from '@tanstack/react-query';
import { DatePicker, Form, Input, Modal, Radio, message } from 'antd';
import dayjs from 'dayjs';
import { useEffect } from 'react';
import { actualizarEmpleado, crearEmpleado } from '../api';
import type { Empleado, EmpleadoInput } from '../types';

interface Props {
  open: boolean;
  empleado: Empleado | null;
  onClose: () => void;
}

const OPCIONES_ACTIVO = [
  { value: true, label: 'Sí' },
  { value: false, label: 'No' },
];

type FormValues = Omit<EmpleadoInput, 'fecha_inactivo'> & { fecha_inactivo: dayjs.Dayjs | null };

export function EmpleadoFormModal({ open, empleado, onClose }: Props) {
  const [form] = Form.useForm<FormValues>();
  const queryClient = useQueryClient();
  const activo = Form.useWatch('activo', form);

  useEffect(() => {
    if (!open) return;
    form.resetFields();
    if (empleado) {
      form.setFieldsValue({
        nombre_completo: empleado.nombre_completo,
        cargo: empleado.cargo,
        correo: empleado.correo,
        activo: empleado.activo,
        fecha_inactivo: empleado.fecha_inactivo ? dayjs(empleado.fecha_inactivo) : null,
      });
    } else {
      form.setFieldsValue({ activo: true, fecha_inactivo: null });
    }
  }, [open, empleado, form]);

  const mutation = useMutation({
    mutationFn: (values: FormValues) => {
      const payload: EmpleadoInput = {
        ...values,
        fecha_inactivo: values.fecha_inactivo ? values.fecha_inactivo.format('YYYY-MM-DD') : null,
      };
      return empleado ? actualizarEmpleado(empleado.id, payload) : crearEmpleado(payload);
    },
    onSuccess: () => {
      message.success(empleado ? 'Empleado actualizado.' : 'Empleado creado.');
      queryClient.invalidateQueries({ queryKey: ['empleados'] });
      onClose();
    },
    onError: () => message.error('No se pudo guardar el empleado. Revisa los datos e intenta de nuevo.'),
  });

  return (
    <Modal
      title={empleado ? 'Editar empleado' : 'Nuevo empleado'}
      open={open}
      onCancel={onClose}
      onOk={() => form.submit()}
      confirmLoading={mutation.isPending}
      destroyOnHidden
      width={480}
    >
      <Form form={form} layout="vertical" onFinish={(values) => mutation.mutate(values)}>
        <Form.Item
          name="nombre_completo"
          label="Nombre completo"
          rules={[{ required: true, message: 'Ingresa el nombre completo' }]}
        >
          <Input />
        </Form.Item>
        <Form.Item name="cargo" label="Cargo">
          <Input />
        </Form.Item>
        <Form.Item name="correo" label="Correo" rules={[{ type: 'email', message: 'Correo inválido' }]}>
          <Input />
        </Form.Item>
        <Form.Item name="activo" label="¿Activo en la organización?" rules={[{ required: true }]}>
          <Radio.Group options={OPCIONES_ACTIVO} optionType="button" buttonStyle="solid" />
        </Form.Item>
        {activo === false && (
          <Form.Item
            name="fecha_inactivo"
            label="Fecha de inactivación"
            extra="Si la dejas vacía, se registra la fecha de hoy."
          >
            <DatePicker format="YYYY-MM-DD" style={{ width: '100%' }} />
          </Form.Item>
        )}
      </Form>
    </Modal>
  );
}

import { DownloadOutlined } from '@ant-design/icons';
import { useMutation } from '@tanstack/react-query';
import { Button, InputNumber, Modal, Select, Typography, message } from 'antd';
import dayjs from 'dayjs';
import { useState } from 'react';
import { descargarFichaObjetivos } from '../api';
import type { Objetivo } from '../types';

interface Props {
  open: boolean;
  objetivos: Objetivo[];
  onClose: () => void;
}

function etiquetaObjetivo(objetivo: Objetivo) {
  return objetivo.objetivo.length > 100 ? `${objetivo.objetivo.slice(0, 100)}...` : objetivo.objetivo;
}

const ANIO_ACTUAL = dayjs().year();

/** Deja elegir, antes de descargar la Ficha Técnica de Planificación de Objetivos
 * (FO-860-16), cuáles objetivos incluir (sin elegir ninguno, se exportan todos, una
 * hoja por cada uno) y el año sobre el que se calcula el avance trimestral
 * (Actividades realizadas/planificadas/% de avance) de cada objetivo. */
export function DescargarFichaObjetivosModal({ open, objetivos, onClose }: Props) {
  const [seleccionados, setSeleccionados] = useState<number[]>([]);
  const [anio, setAnio] = useState(ANIO_ACTUAL);

  const opciones = objetivos.map((o) => ({ value: o.id, label: etiquetaObjetivo(o) }));

  const descargarMutation = useMutation({
    mutationFn: () => descargarFichaObjetivos({ objetivos: seleccionados, anio }),
    onSuccess: () => onClose(),
    onError: () => message.error('No se pudo descargar la ficha técnica de objetivos.'),
  });

  function alCerrar() {
    setSeleccionados([]);
    setAnio(ANIO_ACTUAL);
    onClose();
  }

  return (
    <Modal
      title="Descargar ficha técnica de objetivos (FO-860-16)"
      open={open}
      onCancel={alCerrar}
      footer={[
        <Button key="cancelar" onClick={alCerrar}>Cancelar</Button>,
        <Button
          key="descargar"
          type="primary"
          icon={<DownloadOutlined />}
          loading={descargarMutation.isPending}
          onClick={() => descargarMutation.mutate()}
        >
          Descargar
        </Button>,
      ]}
      destroyOnHidden
    >
      <Typography.Paragraph type="secondary" style={{ marginTop: 0 }}>
        Deja la selección vacía para incluir todos los objetivos (una hoja por cada uno).
      </Typography.Paragraph>
      <div style={{ marginBottom: 14 }}>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>Objetivos</label>
        <Select
          mode="multiple"
          allowClear
          style={{ width: '100%' }}
          placeholder="Todos los objetivos"
          options={opciones}
          value={seleccionados}
          onChange={setSeleccionados}
        />
      </div>
      <div>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>
          Año del avance trimestral
        </label>
        <InputNumber
          style={{ width: '100%' }}
          min={2000}
          max={2100}
          value={anio}
          onChange={(valor) => setAnio(valor ?? ANIO_ACTUAL)}
        />
        <p style={{ color: '#898781', fontSize: 12, marginTop: 4, marginBottom: 0 }}>
          Define sobre qué año se calculan las actividades realizadas/planificadas y el %
          de avance de cada trimestre.
        </p>
      </div>
    </Modal>
  );
}

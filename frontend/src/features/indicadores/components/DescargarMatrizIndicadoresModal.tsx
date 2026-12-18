import { DownloadOutlined } from '@ant-design/icons';
import { useMutation } from '@tanstack/react-query';
import { Button, Modal, Select, Typography, message } from 'antd';
import { useState } from 'react';
import { descargarMatrizIndicadores } from '../api';
import type { FrecuenciaIndicador, TipoIndicador } from '../types';

const NOMBRE_TIPO: Record<TipoIndicador, string> = {
  EFICACIA: 'Eficacia',
  CULTURA_RESULTADO: 'Cultura / Resultado',
  PREVENTIVO_OPERATIVO: 'Preventivo / Operativo',
  CONTINUIDAD_OPERATIVO: 'Continuidad / Operativo',
};

const NOMBRE_FRECUENCIA: Record<FrecuenciaIndicador, string> = {
  MENSUAL: 'Mensual',
  TRIMESTRAL: 'Trimestral',
  SEMESTRAL: 'Semestral',
  ANUAL: 'Anual',
};

const OPCIONES_TIPO = Object.entries(NOMBRE_TIPO).map(([value, label]) => ({ value, label }));
const OPCIONES_FRECUENCIA = Object.entries(NOMBRE_FRECUENCIA).map(([value, label]) => ({ value, label }));

interface Props {
  open: boolean;
  onClose: () => void;
}

/** Deja elegir, antes de descargar la Matriz de Indicadores (MT-440-16), por cuáles
 * tipos y/o frecuencias filtrarla — sin elegir nada en alguno de los 2, ese filtro no
 * se aplica (se exporta ese universo completo). */
export function DescargarMatrizIndicadoresModal({ open, onClose }: Props) {
  const [tipos, setTipos] = useState<TipoIndicador[]>([]);
  const [frecuencias, setFrecuencias] = useState<FrecuenciaIndicador[]>([]);

  const descargarMutation = useMutation({
    mutationFn: () => descargarMatrizIndicadores({ tipos, frecuencias }),
    onSuccess: () => onClose(),
    onError: () => message.error('No se pudo descargar la matriz de indicadores.'),
  });

  function alCerrar() {
    setTipos([]);
    setFrecuencias([]);
    onClose();
  }

  return (
    <Modal
      title="Descargar matriz de indicadores (MT-440-16)"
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
        Deja cada filtro vacío para incluir todos los indicadores en ese criterio.
      </Typography.Paragraph>
      <div style={{ marginBottom: 14 }}>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>Tipo de indicador</label>
        <Select
          mode="multiple"
          allowClear
          style={{ width: '100%' }}
          placeholder="Todos los tipos"
          options={OPCIONES_TIPO}
          value={tipos}
          onChange={setTipos}
        />
      </div>
      <div>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>Frecuencia</label>
        <Select
          mode="multiple"
          allowClear
          style={{ width: '100%' }}
          placeholder="Todas las frecuencias"
          options={OPCIONES_FRECUENCIA}
          value={frecuencias}
          onChange={setFrecuencias}
        />
      </div>
    </Modal>
  );
}

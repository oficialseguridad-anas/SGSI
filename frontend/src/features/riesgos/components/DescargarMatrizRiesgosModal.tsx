import { DownloadOutlined } from '@ant-design/icons';
import { useMutation } from '@tanstack/react-query';
import { Button, Modal, Select, Typography, message } from 'antd';
import { useState } from 'react';
import { descargarMatrizRiesgos } from '../api';
import { NOMBRE_ESTADO_TRATAMIENTO, type EstadoTratamientoConSinTratar } from '../estadoTratamiento';
import { NOMBRE_NIVEL_RIESGO, type NivelDeRiesgo } from '../nivelRiesgo';

const NIVELES_RIESGO: NivelDeRiesgo[] = ['CRITICO', 'ALTO', 'MEDIO', 'BAJO'];
const ESTADOS_TRATAMIENTO: EstadoTratamientoConSinTratar[] = ['SIN_TRATAMIENTO', 'PENDIENTE', 'VENCIDO', 'COMPLETADO'];

const OPCIONES_NIVEL = NIVELES_RIESGO.map((nivel) => ({ value: nivel, label: NOMBRE_NIVEL_RIESGO[nivel] }));
const OPCIONES_ESTADO = ESTADOS_TRATAMIENTO.map((estado) => ({ value: estado, label: NOMBRE_ESTADO_TRATAMIENTO[estado] }));

interface Props {
  open: boolean;
  onClose: () => void;
}

/** Deja elegir, antes de descargar la Matriz de Riesgos (FO-440-14), por cuáles
 * niveles de riesgo/estados de tratamiento filtrarla — sin elegir nada en alguno de
 * los 2, ese filtro no se aplica (se exporta ese universo completo). */
export function DescargarMatrizRiesgosModal({ open, onClose }: Props) {
  const [niveles, setNiveles] = useState<NivelDeRiesgo[]>([]);
  const [estados, setEstados] = useState<EstadoTratamientoConSinTratar[]>([]);

  const descargarMutation = useMutation({
    mutationFn: () => descargarMatrizRiesgos({ niveles, estados }),
    onSuccess: () => onClose(),
    onError: () => message.error('No se pudo descargar la matriz de riesgos.'),
  });

  function alCerrar() {
    setNiveles([]);
    setEstados([]);
    onClose();
  }

  return (
    <Modal
      title="Descargar matriz de riesgos (FO-440-14)"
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
        Deja cada filtro vacío para incluir todos los riesgos en ese criterio.
      </Typography.Paragraph>
      <div style={{ marginBottom: 14 }}>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>Nivel de riesgo</label>
        <Select
          mode="multiple"
          allowClear
          style={{ width: '100%' }}
          placeholder="Todos los niveles"
          options={OPCIONES_NIVEL}
          value={niveles}
          onChange={setNiveles}
        />
      </div>
      <div>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>Estado del tratamiento</label>
        <Select
          mode="multiple"
          allowClear
          style={{ width: '100%' }}
          placeholder="Todos los estados"
          options={OPCIONES_ESTADO}
          value={estados}
          onChange={setEstados}
        />
      </div>
    </Modal>
  );
}

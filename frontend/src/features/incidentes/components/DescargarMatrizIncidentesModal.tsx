import { DownloadOutlined } from '@ant-design/icons';
import { useMutation } from '@tanstack/react-query';
import { Button, Modal, Select, Typography, message } from 'antd';
import { useState } from 'react';
import { descargarMatrizIncidentes } from '../api';
import { NOMBRE_TIPO_INCIDENTE } from '../tipoIncidente';
import type { TipoIncidente } from '../types';

const TIPOS_INCIDENTE: TipoIncidente[] = ['EVENTO', 'INCIDENTE'];
const OPCIONES_TIPO = TIPOS_INCIDENTE.map((tipo) => ({ value: tipo, label: NOMBRE_TIPO_INCIDENTE[tipo] }));

interface Props {
  open: boolean;
  onClose: () => void;
}

/** Deja elegir, antes de descargar la Matriz de Incidentes (MT-860-09), por cuáles
 * tipos (Evento/Incidente) filtrarla — sin elegir ninguno, se exporta todo. */
export function DescargarMatrizIncidentesModal({ open, onClose }: Props) {
  const [tipos, setTipos] = useState<TipoIncidente[]>([]);

  const descargarMutation = useMutation({
    mutationFn: () => descargarMatrizIncidentes({ tipos }),
    onSuccess: () => onClose(),
    onError: () => message.error('No se pudo descargar la matriz de incidentes.'),
  });

  function alCerrar() {
    setTipos([]);
    onClose();
  }

  return (
    <Modal
      title="Descargar matriz de incidentes (MT-860-09)"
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
        Deja el filtro vacío para incluir todos los registros, o elige uno o varios tipos.
      </Typography.Paragraph>
      <div>
        <label style={{ display: 'block', marginBottom: 6, fontWeight: 500 }}>Tipo</label>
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
    </Modal>
  );
}

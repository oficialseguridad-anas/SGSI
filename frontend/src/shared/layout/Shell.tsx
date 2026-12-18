import {
  AimOutlined,
  AlertOutlined,
  ApartmentOutlined,
  AuditOutlined,
  CalendarOutlined,
  CloudUploadOutlined,
  DashboardOutlined,
  ScheduleOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  FlagOutlined,
  FolderOutlined,
  HomeOutlined,
  IdcardOutlined,
  KeyOutlined,
  LaptopOutlined,
  LineChartOutlined,
  LockOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  MoonOutlined,
  OrderedListOutlined,
  SafetyCertificateOutlined,
  SafetyOutlined,
  SolutionOutlined,
  SunOutlined,
  TeamOutlined,
  UserOutlined,
  UserSwitchOutlined,
  WarningOutlined,
} from '@ant-design/icons';
import { Avatar, Badge, Button, Dropdown, Layout, Menu, Tooltip, type MenuProps } from 'antd';
import { useState, type SyntheticEvent } from 'react';
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../app/AuthContext';
import { usePendientesSeguimiento } from '../../features/dashboard/pendientes';
import { useColorScheme } from '../theme/colorScheme';
import { BRAND, LOGO_SRC } from '../theme/brand';

function ocultarSiFallaLogo(evento: SyntheticEvent<HTMLImageElement>) {
  evento.currentTarget.style.display = 'none';
}

const { Header, Sider, Content } = Layout;

interface NavItem {
  key: string;
  path?: string;
  label: string;
  icon: React.ReactNode;
  perm?: string;
  adminOnly?: boolean;
  children?: NavItem[];
}

const NAV_ITEMS: NavItem[] = [
  { key: 'dashboard', path: '/', label: 'Dashboard', icon: <DashboardOutlined /> },
  { key: 'activos', path: '/activos', label: 'Activos', icon: <DatabaseOutlined />, perm: 'activos.view_activo' },
  { key: 'riesgos', path: '/riesgos', label: 'Riesgos', icon: <WarningOutlined />, perm: 'riesgos.view_riesgo' },
  {
    key: 'controles',
    path: '/controles',
    label: 'Controles (SoA)',
    icon: <SafetyCertificateOutlined />,
    perm: 'controles.view_aplicabilidadcontrol',
  },
  {
    key: 'seguimiento-anexo-a',
    label: 'Seguimiento Anexo A',
    icon: <FolderOutlined />,
    children: [
      { key: 'seguimiento-organizacionales', path: '/seguimiento-anexo-a/organizacionales', label: 'Organizacionales', icon: <ApartmentOutlined /> },
      { key: 'seguimiento-personas', path: '/seguimiento-anexo-a/personas', label: 'Personas', icon: <IdcardOutlined /> },
      { key: 'seguimiento-fisicos', path: '/seguimiento-anexo-a/fisicos', label: 'Físicos', icon: <HomeOutlined /> },
      { key: 'seguimiento-tecnologicos', path: '/seguimiento-anexo-a/tecnologicos', label: 'Tecnológicos', icon: <LaptopOutlined /> },
    ],
  },
  {
    key: 'incidentes',
    path: '/incidentes',
    label: 'Matriz de incidentes',
    icon: <AlertOutlined />,
    perm: 'incidentes.view_incidente',
  },
  {
    key: 'documentos',
    path: '/documentos',
    label: 'Documentos',
    icon: <FileTextOutlined />,
    perm: 'documentos.view_documento',
  },
  {
    key: 'indicadores',
    path: '/indicadores',
    label: 'Indicadores',
    icon: <LineChartOutlined />,
    perm: 'indicadores.view_indicador',
  },
  {
    key: 'objetivos',
    path: '/objetivos',
    label: 'Objetivos',
    icon: <AimOutlined />,
    perm: 'objetivos.view_objetivo',
  },
  {
    key: 'revision-direccion',
    path: '/revision-direccion',
    label: 'Revisión por la Dirección',
    icon: <SolutionOutlined />,
    perm: 'revisiones.view_revisiondireccion',
  },
  {
    key: 'auditoria-interna',
    label: 'Auditoría Interna',
    icon: <ScheduleOutlined />,
    children: [
      { key: 'matriz-priorizacion-auditoria', path: '/matriz-priorizacion-auditoria', label: 'Matriz de Priorización', icon: <OrderedListOutlined /> },
      { key: 'programa-auditoria', path: '/programa-auditoria', label: 'Programa Anual', icon: <CalendarOutlined /> },
      { key: 'auditorias', path: '/auditorias', label: 'Auditorías', icon: <AuditOutlined /> },
      {
        key: 'hallazgos',
        path: '/hallazgos',
        label: 'Hallazgos de auditoría',
        icon: <FlagOutlined />,
        perm: 'auditorias.view_hallazgo',
      },
    ],
  },
  {
    key: 'gestion-usuarios',
    label: 'Gestión de Usuarios',
    icon: <TeamOutlined />,
    children: [
      { key: 'empleados', path: '/empleados', label: 'Empleados', icon: <UserOutlined />, perm: 'accounts.view_empleado' },
      { key: 'usuarios', path: '/usuarios', label: 'Usuarios', icon: <UserSwitchOutlined />, adminOnly: true },
      { key: 'roles', path: '/roles', label: 'Roles', icon: <LockOutlined />, adminOnly: true },
    ],
  },
];

const NAV_ITEMS_ADMINISTRACION: NavItem[] = [
  { key: 'backups', path: '/backups', label: 'Backups', icon: <CloudUploadOutlined />, adminOnly: true },
  { key: 'seguridad', path: '/seguridad', label: 'Seguridad', icon: <SafetyOutlined /> },
];

// Conteo de seguimientos pendientes (periodo actualmente exigido sin registrar) que se
// muestra como insignia junto al ítem del menú correspondiente — mismo criterio que la
// columna "Estado de seguimiento" de Indicadores, extendido a Objetivos.
const PENDIENTES_POR_ITEM: Record<
  string,
  'pendientesIndicadores' | 'pendientesActividades' | 'pendientesTratamientos'
> = {
  indicadores: 'pendientesIndicadores',
  objetivos: 'pendientesActividades',
  riesgos: 'pendientesTratamientos',
};

export function Shell() {
  const { user, logout, hasPerm } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [esMovil, setEsMovil] = useState(false);
  const { scheme, toggle: alternarEsquema } = useColorScheme();
  const { pendientesIndicadores, pendientesActividades, pendientesTratamientos } = usePendientesSeguimiento();
  const conteosPendientes = { pendientesIndicadores, pendientesActividades, pendientesTratamientos };

  function etiquetaConBadge(item: NavItem) {
    const clave = PENDIENTES_POR_ITEM[item.key];
    const cantidad = clave ? conteosPendientes[clave].length : 0;
    return (
      <Link to={item.path!} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        {item.label}
        {cantidad > 0 && <Badge count={cantidad} size="small" style={{ marginLeft: 8 }} />}
      </Link>
    );
  }

  function construir(navItems: NavItem[]): NonNullable<MenuProps['items']> {
    return navItems
      .filter((item) => (!item.perm || hasPerm(item.perm)) && (!item.adminOnly || user?.is_superuser))
      .map((item) =>
        item.children
          ? { key: item.key, icon: item.icon, label: item.label, children: construir(item.children) }
          : { key: item.key, icon: item.icon, label: etiquetaConBadge(item) },
      );
  }

  const itemsAdministracion = construir(NAV_ITEMS_ADMINISTRACION);
  const items: NonNullable<MenuProps['items']> = [
    { key: 'grupo-modulos', type: 'group', label: 'Módulos SGSI', children: construir(NAV_ITEMS) },
    ...(itemsAdministracion.length
      ? [{ key: 'grupo-administracion', type: 'group' as const, label: 'Administración', children: itemsAdministracion }]
      : []),
  ];

  function encontrarSeleccionado(navItems: NavItem[], pathname: string): string | undefined {
    for (const item of navItems) {
      if (item.path === pathname) return item.key;
      if (item.children) {
        const encontrado = encontrarSeleccionado(item.children, pathname);
        if (encontrado) return encontrado;
      }
    }
    return undefined;
  }

  const selectedKey =
    encontrarSeleccionado(NAV_ITEMS, location.pathname) ??
    encontrarSeleccionado(NAV_ITEMS_ADMINISTRACION, location.pathname) ??
    'dashboard';

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        collapsible
        collapsed={collapsed}
        onCollapse={setCollapsed}
        trigger={null}
        breakpoint="lg"
        onBreakpoint={setEsMovil}
        width={248}
        collapsedWidth={esMovil ? 0 : 80}
        style={{ position: 'sticky', top: 0, height: '100vh', overflowY: 'auto' }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            padding: collapsed ? '16px 8px' : '16px',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
          }}
        >
          <img
            src={LOGO_SRC}
            alt="ANAS WAYUU E.P.S.I."
            style={{ height: 28, width: 28, objectFit: 'contain', flexShrink: 0 }}
            onError={ocultarSiFallaLogo}
          />
          {!collapsed && (
            <span style={{ color: '#fff', fontWeight: 600, fontSize: 14, lineHeight: 1.2 }}>
              ANAS WAYUU EPSI
              <br />
              <span style={{ fontWeight: 400, fontSize: 11, color: 'rgba(255,255,255,0.75)' }}>SGSI ISO 27001</span>
            </span>
          )}
        </div>
        <Menu theme="dark" mode="inline" selectedKeys={[selectedKey]} items={items} />
      </Sider>
      <Layout>
        <Header
          style={{
            background: BRAND.tealDark,
            padding: '0 12px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            position: 'sticky',
            top: 0,
            zIndex: 10,
            boxShadow: '0 2px 8px rgba(0,0,0,0.12)',
          }}
        >
          <Button
            type="text"
            className="shell-header-icon-btn"
            icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            onClick={() => setCollapsed((prev) => !prev)}
            style={{ color: '#fff' }}
          />
          <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            <Tooltip title={scheme === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}>
              <Button
                type="text"
                className="shell-header-icon-btn"
                icon={scheme === 'dark' ? <SunOutlined /> : <MoonOutlined />}
                onClick={alternarEsquema}
                style={{ color: '#fff' }}
              />
            </Tooltip>
            <Dropdown
              menu={{
                items: [
                  { key: 'cambiar-password', icon: <KeyOutlined />, label: 'Cambiar contraseña' },
                  { type: 'divider' },
                  { key: 'logout', icon: <LogoutOutlined />, label: 'Cerrar sesión' },
                ],
                onClick: ({ key }) => {
                  if (key === 'cambiar-password') {
                    navigate('/cambiar-password');
                    return;
                  }
                  logout();
                  navigate('/login');
                },
              }}
            >
              <div
                className="shell-header-user-trigger"
                style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8, color: '#fff' }}
              >
                <Avatar size="small" style={{ background: BRAND.orange }}>
                  {user?.nombre_completo?.charAt(0).toUpperCase() ?? '?'}
                </Avatar>
                <span>{user?.nombre_completo ?? user?.email}</span>
              </div>
            </Dropdown>
          </div>
        </Header>
        <Content className="app-content">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  );
}

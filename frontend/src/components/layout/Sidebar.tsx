/** Application sidebar navigation. */
import React from 'react'
import { Layout, Menu } from 'antd'
import {
  DashboardOutlined,
  WarningOutlined,
  AlertOutlined,
  UploadOutlined,
  UserOutlined,
  SafetyCertificateOutlined,
  AuditOutlined,
} from '@ant-design/icons'
import { useNavigate, useLocation } from 'react-router-dom'

const { Sider } = Layout

const menuItems = [
  { key: '/dashboard', icon: <DashboardOutlined />, label: '态势总览' },
  { key: '/threats', icon: <WarningOutlined />, label: '威胁情报' },
  { key: '/alerts', icon: <AlertOutlined />, label: '告警管理' },
  { key: '/alert-rules', icon: <SafetyCertificateOutlined />, label: '告警规则' },
  { key: '/collector', icon: <UploadOutlined />, label: '情报采集' },
  { key: '/users', icon: <UserOutlined />, label: '用户管理' },
  { key: '/audit-logs', icon: <AuditOutlined />, label: '审计日志' },
]

export const AppSidebar: React.FC = () => {
  const navigate = useNavigate()
  const location = useLocation()

  const selectedKey = '/' + location.pathname.split('/')[1]

  return (
    <Sider breakpoint="lg" collapsedWidth={60} theme="light">
      <div
        style={{
          height: 64,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontWeight: 700,
          fontSize: 16,
          color: '#1677ff',
          borderBottom: '1px solid #f0f0f0',
        }}
      >
        威胁情报平台
      </div>
      <Menu
        mode="inline"
        selectedKeys={[selectedKey]}
        items={menuItems}
        onClick={({ key }) => navigate(key)}
      />
    </Sider>
  )
}

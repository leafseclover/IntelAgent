/** Application header with theme toggle, notifications, and user menu. */
import React, { useEffect, useState } from 'react'
import { Layout, Button, Badge, Dropdown, Avatar, Space, Popover, List, Tag as AntTag, message } from 'antd'
import {
  SunOutlined,
  MoonOutlined,
  BellOutlined,
  UserOutlined,
  LogoutOutlined,
  KeyOutlined,
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { useThemeStore } from '@/stores/themeStore'
import { useAuthStore } from '@/stores/authStore'
import { notificationsApi, authApi } from '@/services/api'
import type { Notification } from '@/types'

const { Header: AntHeader } = Layout

export const AppHeader: React.FC = () => {
  const navigate = useNavigate()
  const { mode, toggle } = useThemeStore()
  const { user, logout, token, refreshToken: rt } = useAuthStore()
  const [notifCount, setNotifCount] = useState(0)
  const [notifList, setNotifList] = useState<Notification[]>([])

  useEffect(() => {
    const fetchNotifs = async () => {
      try {
        const res = await notificationsApi.unreadCount()
        setNotifCount(res.data.data?.count ?? 0)
      } catch {
        // ignore
      }
    }
    fetchNotifs()
    const interval = setInterval(fetchNotifs, 30000)
    return () => clearInterval(interval)
  }, [])

  const fetchNotifications = async () => {
    try {
      const res = await notificationsApi.list()
      setNotifList(res.data.data ?? [])
    } catch {
      // ignore
    }
  }

  const handleLogout = async () => {
    try {
      await authApi.logout(rt ?? undefined)
    } catch {
      // ignore
    }
    logout()
    navigate('/login')
  }

  const userMenuItems = [
    { key: 'profile', icon: <UserOutlined />, label: '个人信息' },
    { key: 'password', icon: <KeyOutlined />, label: '修改密码' },
    { type: 'divider' as const },
    { key: 'logout', icon: <LogoutOutlined />, label: '退出登录', danger: true },
  ]

  return (
    <AntHeader
      style={{
        background: mode === 'dark' ? '#141414' : '#fff',
        padding: '0 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        borderBottom: '1px solid #f0f0f0',
      }}
    >
      <div style={{ fontWeight: 600, fontSize: 18 }}>中汽威胁情报平台</div>

      <Space size="middle">
        {/* Theme Toggle */}
        <Button
          type="text"
          icon={mode === 'dark' ? <SunOutlined /> : <MoonOutlined />}
          onClick={toggle}
        />

        {/* Notifications */}
        <Popover
          title="通知"
          trigger="click"
          content={
            <List
              style={{ width: 320, maxHeight: 400 }}
              dataSource={notifList.slice(0, 10)}
              renderItem={(item) => (
                <List.Item>
                  <List.Item.Meta
                    title={
                      <Space>
                        {!item.is_read && <AntTag color="blue">新</AntTag>}
                        {item.title}
                      </Space>
                    }
                    description={item.created_at}
                  />
                </List.Item>
              )}
            />
          }
        >
          <Badge count={notifCount} size="small">
            <Button type="text" icon={<BellOutlined />} onClick={fetchNotifications} />
          </Badge>
        </Popover>

        {/* User Menu */}
        <Dropdown
          menu={{
            items: userMenuItems,
            onClick: ({ key }) => {
              if (key === 'logout') handleLogout()
              if (key === 'password') message.info('修改密码功能即将开放')
            },
          }}
        >
          <Space style={{ cursor: 'pointer' }}>
            <Avatar icon={<UserOutlined />} size="small" />
            <span>{user?.username || '用户'}</span>
          </Space>
        </Dropdown>
      </Space>
    </AntHeader>
  )
}

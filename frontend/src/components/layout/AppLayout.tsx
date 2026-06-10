/** Main application layout with sidebar and header. */
import React from 'react'
import { Layout } from 'antd'
import { Outlet } from 'react-router-dom'
import { AppSidebar } from './Sidebar'
import { AppHeader } from './Header'

const { Content } = Layout

export const AppLayout: React.FC = () => {
  return (
    <Layout style={{ minHeight: '100vh' }}>
      <AppSidebar />
      <Layout>
        <AppHeader />
        <Content style={{ margin: 24, minHeight: 280 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}

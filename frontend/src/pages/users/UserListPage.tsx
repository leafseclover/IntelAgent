/** User management page. */
import React, { useEffect, useState } from 'react'
import {
  Card, Table, Button, Modal, Form, Input, Select, Space, message, Tag,
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { usersApi, rolesApi } from '@/services/api'
import type { User, Role } from '@/types'

export const UserListPage: React.FC = () => {
  const [data, setData] = useState<User[]>([])
  const [roles, setRoles] = useState<Role[]>([])
  const [loading, setLoading] = useState(false)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingUser, setEditingUser] = useState<User | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await usersApi.list({ page })
      setData(res.data.data?.results || res.data.data || [])
      setTotal(res.data.meta?.total || 0)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => { fetchData() }, [page])
  useEffect(() => { rolesApi.list().then(r => setRoles(r.data.data || [])).catch(() => {}) }, [])

  const handleSubmit = async () => {
    const values = await form.validateFields()
    try {
      if (editingUser) {
        await usersApi.update(editingUser.id, values)
        message.success('用户已更新')
      } else {
        await usersApi.create(values)
        message.success('用户已创建')
      }
      setModalOpen(false); form.resetFields(); setEditingUser(null)
      fetchData()
    } catch { message.error('操作失败') }
  }

  const handleDelete = (id: string) => {
    Modal.confirm({
      title: '确认删除', content: '确定要删除此用户吗？',
      onOk: async () => { await usersApi.delete(id); message.success('已删除'); fetchData() },
    })
  }

  const columns = [
    { title: '用户名', dataIndex: 'username', key: 'username' },
    { title: '邮箱', dataIndex: 'email', key: 'email' },
    { title: '角色', dataIndex: 'role_name', key: 'role_name',
      render: (r: string) => r ? <Tag>{r}</Tag> : '-' },
    { title: '状态', dataIndex: 'is_active', key: 'is_active',
      render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '活跃' : '禁用'}</Tag> },
    { title: '注册时间', dataIndex: 'date_joined', key: 'date_joined', width: 160 },
    { title: '操作', key: 'action', width: 120,
      render: (_: unknown, r: User) => (
        <Space>
          <Button size="small" icon={<EditOutlined />}
            onClick={() => { setEditingUser(r); form.setFieldsValue(r); setModalOpen(true) }} />
          <Button size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(r.id)} />
        </Space>
      ) },
  ]

  return (
    <Card
      title="用户管理"
      extra={<Button type="primary" icon={<PlusOutlined />}
        onClick={() => { setEditingUser(null); form.resetFields(); setModalOpen(true) }}>新增用户</Button>}
    >
      <Table dataSource={data} columns={columns} rowKey="id" loading={loading}
        pagination={{ current: page, pageSize: 20, total, onChange: (p) => setPage(p), showTotal: (t) => `共 ${t} 条` }} />

      <Modal title={editingUser ? '编辑用户' : '新增用户'} open={modalOpen}
        onOk={handleSubmit} onCancel={() => { setModalOpen(false); form.resetFields(); setEditingUser(null) }}>
        <Form form={form} layout="vertical">
          <Form.Item name="username" label="用户名" rules={[{ required: true }]}>
            <Input disabled={!!editingUser} />
          </Form.Item>
          {!editingUser && (
            <Form.Item name="password" label="密码" rules={[{ required: true, min: 8 }]}>
              <Input.Password />
            </Form.Item>
          )}
          <Form.Item name="email" label="邮箱" rules={[{ type: 'email' }]}>
            <Input />
          </Form.Item>
          <Form.Item name="role" label="角色">
            <Select allowClear options={roles.map(r => ({ label: r.name, value: r.id }))} />
          </Form.Item>
          <Form.Item name="is_active" label="状态" initialValue={true}>
            <Select options={[{ label: '活跃', value: true }, { label: '禁用', value: false }]} />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

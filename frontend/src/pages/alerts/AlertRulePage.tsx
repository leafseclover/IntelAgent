/** Alert rule configuration page. */
import React, { useEffect, useState } from 'react'
import {
  Card, Table, Button, Modal, Form, Input, Select, Switch, Space, message, Tag,
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { alertRulesApi } from '@/services/api'
import type { AlertRule } from '@/types'

export const AlertRulePage: React.FC = () => {
  const [data, setData] = useState<AlertRule[]>([])
  const [loading, setLoading] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<AlertRule | null>(null)
  const [form] = Form.useForm()

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await alertRulesApi.list()
      setData(res.data.data?.results || res.data.data || [])
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }

  useEffect(() => { fetchData() }, [])

  const handleSubmit = async () => {
    const values = await form.validateFields()
    try {
      if (editingRule) {
        await alertRulesApi.update(editingRule.id, values)
        message.success('规则已更新')
      } else {
        await alertRulesApi.create(values)
        message.success('规则已创建')
      }
      setModalOpen(false)
      form.resetFields()
      setEditingRule(null)
      fetchData()
    } catch { message.error('操作失败') }
  }

  const handleDelete = async (id: string) => {
    Modal.confirm({
      title: '确认删除',
      content: '确定要删除此告警规则吗？',
      onOk: async () => {
        await alertRulesApi.delete(id)
        message.success('已删除')
        fetchData()
      },
    })
  }

  const columns = [
    { title: '名称', dataIndex: 'name', key: 'name' },
    { title: '描述', dataIndex: 'description', key: 'description', ellipsis: true },
    { title: '启用', dataIndex: 'enabled', key: 'enabled',
      render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '已启用' : '已禁用'}</Tag> },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
    { title: '操作', key: 'action', width: 120,
      render: (_: unknown, r: AlertRule) => (
        <Space>
          <Button size="small" icon={<EditOutlined />}
            onClick={() => { setEditingRule(r); form.setFieldsValue(r); setModalOpen(true) }} />
          <Button size="small" danger icon={<DeleteOutlined />} onClick={() => handleDelete(r.id)} />
        </Space>
      ) },
  ]

  return (
    <Card
      title="告警规则"
      extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingRule(null); form.resetFields(); setModalOpen(true) }}>新增规则</Button>}
    >
      <Table dataSource={data} columns={columns} rowKey="id" loading={loading} />

      <Modal
        title={editingRule ? '编辑规则' : '新增规则'}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => { setModalOpen(false); form.resetFields(); setEditingRule(null) }}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="规则名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Form.Item name="enabled" label="启用" valuePropName="checked" initialValue={true}>
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

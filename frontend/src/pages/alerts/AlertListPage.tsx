/** Alert list and management page. */
import React, { useEffect, useState, useCallback } from 'react'
import {
  Table, Card, Tag, Select, Drawer, Descriptions, Button, Space, message,
} from 'antd'
import { alertsApi } from '@/services/api'
import type { Alert, AlertDetail } from '@/types'

const severityColors: Record<string, string> = {
  critical: '#ff4d4f', high: '#fa8c16', medium: '#fadb14', low: '#1677ff',
}
const statusColors: Record<string, string> = {
  pending: 'orange', processing: 'blue', resolved: 'green', dismissed: 'default',
}

export const AlertListPage: React.FC = () => {
  const [data, setData] = useState<Alert[]>([])
  const [loading, setLoading] = useState(false)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filterStatus, setFilterStatus] = useState<string | undefined>()
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [selectedAlert, setSelectedAlert] = useState<AlertDetail | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = { page, page_size: 20 }
      if (filterStatus) params.status = filterStatus
      const res = await alertsApi.list(params)
      setData(res.data.data?.results || res.data.data || [])
      setTotal(res.data.meta?.total || 0)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }, [page, filterStatus])

  useEffect(() => { fetchData() }, [fetchData])

  const openDetail = async (id: string) => {
    setDetailLoading(true)
    setDrawerOpen(true)
    try {
      const res = await alertsApi.detail(id)
      setSelectedAlert(res.data.data)
    } catch { setSelectedAlert(null) }
    finally { setDetailLoading(false) }
  }

  const handleStatusChange = async (id: string, newStatus: string) => {
    try {
      await alertsApi.update(id, { status: newStatus })
      message.success('状态已更新')
      fetchData()
    } catch { message.error('更新失败') }
  }

  const columns = [
    { title: '告警标题', dataIndex: 'title', key: 'title', ellipsis: true,
      render: (t: string, r: Alert) => <a onClick={() => openDetail(r.id)}>{t}</a> },
    { title: '等级', dataIndex: 'severity', key: 'severity',
      render: (s: string) => <Tag color={severityColors[s]}>{s}</Tag> },
    { title: '状态', dataIndex: 'status', key: 'status',
      render: (s: string, r: Alert) => (
        <Select
          value={s} size="small"
          style={{ width: 100 }}
          onChange={(v) => handleStatusChange(r.id, v)}
          options={[
            { label: '待处理', value: 'pending' },
            { label: '处理中', value: 'processing' },
            { label: '已解决', value: 'resolved' },
            { label: '已忽略', value: 'dismissed' },
          ]}
        />
      ) },
    { title: '关联情报', dataIndex: 'intel_title', key: 'intel_title', ellipsis: true },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
  ]

  return (
    <Card title="告警管理">
      <Space style={{ marginBottom: 16 }}>
        <Select
          placeholder="筛选状态" allowClear style={{ width: 130 }}
          onChange={(v) => { setFilterStatus(v); setPage(1) }}
          options={[
            { label: '待处理', value: 'pending' },
            { label: '处理中', value: 'processing' },
            { label: '已解决', value: 'resolved' },
            { label: '已忽略', value: 'dismissed' },
          ]}
        />
      </Space>
      <Table
        dataSource={data} columns={columns} rowKey="id" loading={loading}
        pagination={{
          current: page, pageSize: 20, total,
          onChange: (p) => setPage(p),
          showTotal: (t) => `共 ${t} 条`,
        }}
      />

      <Drawer
        title="告警详情" open={drawerOpen} onClose={() => setDrawerOpen(false)}
        width={520} loading={detailLoading}
      >
        {selectedAlert && (
          <Descriptions column={1} bordered size="small">
            <Descriptions.Item label="标题">{selectedAlert.title}</Descriptions.Item>
            <Descriptions.Item label="等级">
              <Tag color={severityColors[selectedAlert.severity]}>{selectedAlert.severity}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={statusColors[selectedAlert.status]}>{selectedAlert.status}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="描述">{selectedAlert.description || '-'}</Descriptions.Item>
            <Descriptions.Item label="规则">{selectedAlert.rule_name || '-'}</Descriptions.Item>
            <Descriptions.Item label="处理备注">{selectedAlert.resolution_notes || '-'}</Descriptions.Item>
            <Descriptions.Item label="创建时间">{selectedAlert.created_at}</Descriptions.Item>
          </Descriptions>
        )}
      </Drawer>
    </Card>
  )
}

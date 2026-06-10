/** Audit log page (read-only, admin only). */
import React, { useEffect, useState, useCallback } from 'react'
import { Card, Table, Tag, Select, Space } from 'antd'
import { auditLogsApi } from '@/services/api'
import type { AuditLog } from '@/types'

const actionColors: Record<string, string> = {
  login: 'green', logout: 'default',
  create: 'blue', update: 'orange', delete: 'red',
  import: 'purple', export: 'cyan',
}

export const AuditLogPage: React.FC = () => {
  const [data, setData] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(false)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [filterAction, setFilterAction] = useState<string | undefined>()

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = { page, page_size: 30 }
      if (filterAction) params.action = filterAction
      const res = await auditLogsApi.list(params)
      setData(res.data.data?.results || res.data.data || [])
      setTotal(res.data.meta?.total || 0)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }, [page, filterAction])

  useEffect(() => { fetchData() }, [fetchData])

  const columns = [
    { title: '用户', dataIndex: 'username', key: 'username', render: (v: string) => v || '-' },
    { title: '操作', dataIndex: 'action', key: 'action',
      render: (a: string) => <Tag color={actionColors[a]}>{a}</Tag> },
    { title: '模块', dataIndex: 'module', key: 'module' },
    { title: '对象', dataIndex: 'object_repr', key: 'object_repr', ellipsis: true },
    { title: 'IP', dataIndex: 'ip_address', key: 'ip_address' },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 170 },
  ]

  return (
    <Card title="审计日志">
      <Space style={{ marginBottom: 16 }}>
        <Select
          placeholder="操作类型" allowClear style={{ width: 130 }}
          onChange={(v) => { setFilterAction(v); setPage(1) }}
          options={[
            { label: '登录', value: 'login' },
            { label: '创建', value: 'create' },
            { label: '更新', value: 'update' },
            { label: '删除', value: 'delete' },
            { label: '导入', value: 'import' },
          ]}
        />
      </Space>
      <Table
        dataSource={data} columns={columns} rowKey="id" loading={loading}
        pagination={{
          current: page, pageSize: 30, total,
          onChange: (p) => setPage(p),
          showTotal: (t) => `共 ${t} 条`,
        }}
        size="small"
      />
    </Card>
  )
}

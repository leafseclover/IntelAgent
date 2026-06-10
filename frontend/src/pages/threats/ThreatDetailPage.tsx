/** Threat intelligence detail page. */
import React, { useEffect, useState } from 'react'
import {
  Card, Descriptions, Tag, Spin, Button, Space, Table, Timeline, Divider,
} from 'antd'
import { EditOutlined, ArrowLeftOutlined } from '@ant-design/icons'
import { useParams, useNavigate } from 'react-router-dom'
import { threatsApi } from '@/services/api'
import type { ThreatIntel, IOC } from '@/types'

const severityLabels: Record<string, { label: string; color: string }> = {
  critical: { label: '严重', color: '#ff4d4f' },
  high: { label: '高危', color: '#fa8c16' },
  medium: { label: '中危', color: '#fadb14' },
  low: { label: '低危', color: '#1677ff' },
}

export const ThreatDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [threat, setThreat] = useState<ThreatIntel | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    threatsApi.detail(id).then((res) => {
      setThreat(res.data.data)
    }).finally(() => setLoading(false))
  }, [id])

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '80px auto' }} />
  if (!threat) return <div>情报未找到</div>

  const severity = severityLabels[threat.severity] || { label: threat.severity, color: 'default' }

  const iocColumns = [
    { title: '类型', dataIndex: 'ioc_type', key: 'ioc_type' },
    { title: '值', dataIndex: 'value', key: 'value', ellipsis: true },
    { title: '置信度', dataIndex: 'confidence', key: 'confidence' },
    { title: '活跃', dataIndex: 'is_active', key: 'is_active',
      render: (v: boolean) => v ? '是' : '否' },
  ]

  return (
    <div>
      <Space style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/threats')}>返回列表</Button>
        <Button icon={<EditOutlined />} onClick={() => navigate(`/threats/${id}/edit`)} type="primary">编辑</Button>
      </Space>

      <Card>
        <Descriptions title={threat.title} column={2} bordered>
          <Descriptions.Item label="威胁类型">{threat.threat_type}</Descriptions.Item>
          <Descriptions.Item label="严重级别">
            <Tag color={severity.color}>{severity.label}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="来源">{threat.source}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag>{threat.status}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label="创建人">{threat.created_by_name || '-'}</Descriptions.Item>
          <Descriptions.Item label="创建时间">{threat.created_at}</Descriptions.Item>
          <Descriptions.Item label="标签" span={2}>
            {threat.tags?.map(t => <Tag key={t.id} color={t.color}>{t.name}</Tag>) || '-'}
          </Descriptions.Item>
          <Descriptions.Item label="描述" span={2}>
            {threat.description || '暂无描述'}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Divider />

      <Card title={`关联 IOC (${threat.iocs?.length || 0})`}>
        <Table dataSource={threat.iocs || []} columns={iocColumns} rowKey="id" pagination={false} size="small" />
      </Card>
    </div>
  )
}

/** Dashboard page with threat intelligence overview charts. */
import React, { useEffect, useState } from 'react'
import { Row, Col, Card, Statistic, Spin, Table, Tag, Timeline, Tabs } from 'antd'
import {
  WarningOutlined,
  AlertOutlined,
  FileProtectOutlined,
  SafetyOutlined,
} from '@ant-design/icons'
import { dashboardApi } from '@/services/api'
import type { DashboardSummary, ThreatIntelListItem, Alert } from '@/types'

const severityColors: Record<string, string> = {
  critical: 'red',
  high: 'orange',
  medium: 'gold',
  low: 'blue',
}

export const DashboardPage: React.FC = () => {
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [recentThreats, setRecentThreats] = useState<ThreatIntelListItem[]>([])
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [sumRes, threatRes, alertRes] = await Promise.all([
          dashboardApi.summary(),
          dashboardApi.recentThreats(),
          dashboardApi.recentAlerts(),
        ])
        setSummary(sumRes.data.data)
        setRecentThreats(threatRes.data.data || [])
        setRecentAlerts(alertRes.data.data || [])
      } catch (err) {
        console.error('Dashboard fetch error:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchData()
  }, [])

  const threatColumns = [
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '等级', dataIndex: 'severity', key: 'severity',
      render: (s: string) => <Tag color={severityColors[s]}>{s}</Tag>,
    },
    { title: '类型', dataIndex: 'threat_type', key: 'threat_type' },
    { title: '来源', dataIndex: 'source', key: 'source' },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
  ]

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '80px auto' }} />

  return (
    <div>
      {/* Stat Cards */}
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="今日威胁"
              value={summary?.today_threats ?? 0}
              prefix={<WarningOutlined style={{ color: '#ff4d4f' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="活跃告警"
              value={summary?.active_alerts ?? 0}
              prefix={<AlertOutlined style={{ color: '#fa8c16' }} />}
              valueStyle={{ color: summary && summary.active_alerts > 0 ? '#fa8c16' : undefined }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="待处理情报"
              value={summary?.pending_intel ?? 0}
              prefix={<FileProtectOutlined style={{ color: '#1677ff' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="情报总数"
              value={summary?.total_threats ?? 0}
              prefix={<SafetyOutlined style={{ color: '#52c41a' }} />}
            />
          </Card>
        </Col>
      </Row>

      {/* Recent Data */}
      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={16}>
          <Card title="最新威胁情报">
            <Table
              dataSource={recentThreats}
              columns={threatColumns}
              rowKey="id"
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="近期告警活动">
            <Timeline
              items={recentAlerts.map((a) => ({
                color: severityColors[a.severity] || 'gray',
                children: (
                  <div>
                    <div style={{ fontWeight: 500 }}>{a.title}</div>
                    <div style={{ fontSize: 12, color: '#999' }}>{a.created_at}</div>
                  </div>
                ),
              }))}
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

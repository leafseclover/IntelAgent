/** Dashboard page with threat intelligence overview charts. */
import React, { useEffect, useState } from 'react'
import { Row, Col, Card, Statistic, Spin, Table, Tag, Timeline, Radio, Empty, Flex } from 'antd'
import {
  WarningOutlined,
  AlertOutlined,
  FileProtectOutlined,
  SafetyOutlined,
} from '@ant-design/icons'
import { useThemeStore } from '@/stores/themeStore'
import { dashboardApi } from '@/services/api'
import type { DashboardSummary, ThreatIntelListItem, Alert, SeverityItem, TrendItem } from '@/types'

// Lazy-load charts to avoid SSR issues — they register globally on import
const { Pie, Column, Line } = (() => {
  try {
    // eslint-disable-next-line @typescript-eslint/no-var-requires
    return require('@ant-design/charts')
  } catch {
    return { Pie: () => null as any, Column: () => null as any, Line: () => null as any }
  }
})()

const severityColorMap: Record<string, string> = {
  critical: '#ff4d4f',
  high: '#fa8c16',
  medium: '#fadb14',
  low: '#1677ff',
}

const severityLabelMap: Record<string, string> = {
  critical: '严重', high: '高危', medium: '中危', low: '低危',
}

export const DashboardPage: React.FC = () => {
  const themeMode = useThemeStore((s) => s.mode)
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [severityData, setSeverityData] = useState<SeverityItem[]>([])
  const [typeData, setTypeData] = useState<{ threat_type: string; count: number }[]>([])
  const [trendData, setTrendData] = useState<TrendItem[]>([])
  const [trendDays, setTrendDays] = useState(7)
  const [recentThreats, setRecentThreats] = useState<ThreatIntelListItem[]>([])
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true)
      try {
        const [sumRes, sevRes, typeRes, trendRes, threatRes, alertRes] = await Promise.all([
          dashboardApi.summary(),
          dashboardApi.severityDistribution(),
          dashboardApi.typeDistribution(),
          dashboardApi.trend(trendDays),
          dashboardApi.recentThreats(),
          dashboardApi.recentAlerts(),
        ])
        setSummary(sumRes.data.data)
        setSeverityData(sevRes.data.data || [])
        setTypeData(typeRes.data.data || [])
        setTrendData(trendRes.data.data || [])
        setRecentThreats(threatRes.data.data || [])
        setRecentAlerts(alertRes.data.data || [])
      } catch (err) {
        console.error('Dashboard fetch error:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchData()
  }, [trendDays])

  const threatColumns = [
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '等级', dataIndex: 'severity', key: 'severity',
      render: (s: string) => (
        <Tag color={severityColorMap[s] || 'default'}>
          {severityLabelMap[s] || s}
        </Tag>
      ),
    },
    { title: '类型', dataIndex: 'threat_type', key: 'threat_type' },
    { title: '来源', dataIndex: 'source', key: 'source', ellipsis: true },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
  ]

  const isDark = themeMode === 'dark'
  const textColor = isDark ? '#e8e8e8' : '#333'

  if (loading) return <Spin size="large" style={{ display: 'block', margin: '80px auto' }} />

  return (
    <Flex vertical gap={16}>
      {/* Stat Cards */}
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card hoverable>
            <Statistic
              title="今日威胁"
              value={summary?.today_threats ?? 0}
              prefix={<WarningOutlined style={{ color: '#ff4d4f' }} />}
              valueStyle={{ color: '#ff4d4f', fontWeight: 600 }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card hoverable>
            <Statistic
              title="活跃告警"
              value={summary?.active_alerts ?? 0}
              prefix={<AlertOutlined style={{ color: '#fa8c16' }} />}
              valueStyle={{ color: '#fa8c16', fontWeight: 600 }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card hoverable>
            <Statistic
              title="待处理情报"
              value={summary?.pending_intel ?? 0}
              prefix={<FileProtectOutlined style={{ color: '#1677ff' }} />}
              valueStyle={{ color: '#1677ff', fontWeight: 600 }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card hoverable>
            <Statistic
              title="情报总数"
              value={summary?.total_threats ?? 0}
              prefix={<SafetyOutlined style={{ color: '#52c41a' }} />}
              valueStyle={{ color: '#52c41a', fontWeight: 600 }}
            />
          </Card>
        </Col>
      </Row>

      {/* Charts Row */}
      <Row gutter={[16, 16]}>
        {/* Severity Distribution - Donut Chart */}
        <Col xs={24} lg={8}>
          <Card title="威胁等级分布" size="small">
            {severityData.length > 0 ? (
              <Pie
                data={severityData}
                angleField="count"
                colorField="severity"
                radius={0.8}
                innerRadius={0.5}
                label={{
                  text: ({ severity, count }: SeverityItem) =>
                    `${severityLabelMap[severity] || severity}: ${count}`,
                  style: { fill: textColor, fontSize: 11 },
                }}
                color={['#ff4d4f', '#fa8c16', '#fadb14', '#1677ff']}
                legend={{ color: { title: false, position: 'bottom' } }}
                theme={isDark ? 'dark' : 'light'}
                height={240}
              />
            ) : <Empty description="暂无数据" />}
          </Card>
        </Col>

        {/* Trend Chart - Line */}
        <Col xs={24} lg={10}>
          <Card
            title="威胁趋势"
            size="small"
            extra={
              <Radio.Group
                value={trendDays}
                size="small"
                optionType="button"
                buttonStyle="solid"
                onChange={(e) => setTrendDays(e.target.value)}
                options={[
                  { label: '7天', value: 7 },
                  { label: '15天', value: 15 },
                  { label: '30天', value: 30 },
                ]}
              />
            }
          >
            {trendData.length > 0 ? (
              <Line
                data={trendData}
                xField="date"
                yField="count"
                smooth
                point={{ size: 3, shape: 'circle' }}
                axis={{ x: { label: { style: { fill: textColor } } } }}
                theme={isDark ? 'dark' : 'light'}
                height={240}
              />
            ) : <Empty description="暂无数据" />}
          </Card>
        </Col>

        {/* Type Distribution - Column Chart */}
        <Col xs={24} lg={6}>
          <Card title="威胁类型排行" size="small">
            {typeData.length > 0 ? (
              <Column
                data={typeData}
                xField="threat_type"
                yField="count"
                color="#1677ff"
                label={{ text: ({ count }: { count: number }) => count, position: 'top' }}
                theme={isDark ? 'dark' : 'light'}
                height={240}
              />
            ) : <Empty description="暂无数据" />}
          </Card>
        </Col>
      </Row>

      {/* Recent Data */}
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={16}>
          <Card title="最新威胁情报" size="small">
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
          <Card title="近期告警活动" size="small">
            {recentAlerts.length > 0 ? (
              <Timeline
                items={recentAlerts.map((a) => ({
                  color: severityColorMap[a.severity] || 'gray',
                  children: (
                    <div>
                      <div style={{ fontWeight: 500, fontSize: 13 }}>{a.title}</div>
                      <div style={{ fontSize: 12, color: '#999' }}>{a.created_at}</div>
                    </div>
                  ),
                }))}
              />
            ) : <Empty description="暂无告警" />}
          </Card>
        </Col>
      </Row>
    </Flex>
  )
}

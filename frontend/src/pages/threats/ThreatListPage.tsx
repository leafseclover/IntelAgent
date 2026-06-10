/** Threat intelligence list page with search, filters, and batch operations. */
import React, { useEffect, useState, useCallback } from 'react'
import {
  Table, Card, Input, Select, Button, Space, Tag, Row, Col,
  DatePicker, Modal, message, Form,
} from 'antd'
import {
  PlusOutlined, DeleteOutlined, ExportOutlined, SearchOutlined,
} from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { threatsApi, tagsApi } from '@/services/api'
import type { ThreatIntelListItem, Tag as TagType } from '@/types'
import dayjs from 'dayjs'

const severityColors: Record<string, string> = {
  critical: '#ff4d4f', high: '#fa8c16', medium: '#fadb14', low: '#1677ff',
}
const severityOptions = [
  { label: '严重', value: 'critical' },
  { label: '高危', value: 'high' },
  { label: '中危', value: 'medium' },
  { label: '低危', value: 'low' },
]

export const ThreatListPage: React.FC = () => {
  const navigate = useNavigate()
  const [data, setData] = useState<ThreatIntelListItem[]>([])
  const [loading, setLoading] = useState(false)
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(20)
  const [search, setSearch] = useState('')
  const [filters, setFilters] = useState<Record<string, unknown>>({})
  const [selectedIds, setSelectedIds] = useState<string[]>([])
  const [tags, setTags] = useState<TagType[]>([])
  const [tagModalOpen, setTagModalOpen] = useState(false)
  const [selectedTagIds, setSelectedTagIds] = useState<string[]>([])

  const fetchData = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, unknown> = {
        page, page_size: pageSize, search,
        ...filters,
      }
      const res = await threatsApi.list(params)
      setData(res.data.data?.results || res.data.data || [])
      setTotal(res.data.meta?.total || 0)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }, [page, pageSize, search, filters])

  useEffect(() => { fetchData() }, [fetchData])
  useEffect(() => { tagsApi.list().then((r) => setTags(r.data.data || [])).catch(() => {}) }, [])

  const handleBatchDelete = async () => {
    Modal.confirm({
      title: '确认批量删除',
      content: `确定删除选中的 ${selectedIds.length} 条情报吗？`,
      onOk: async () => {
        await threatsApi.batchDelete(selectedIds)
        message.success('删除成功')
        setSelectedIds([])
        fetchData()
      },
    })
  }

  const handleExport = async () => {
    try {
      const res = await threatsApi.export({ ...filters, search })
      const blob = new Blob([JSON.stringify(res.data.data, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url; a.download = 'threats_export.json'; a.click()
      URL.revokeObjectURL(url)
    } catch { message.error('导出失败') }
  }

  const columns = [
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true,
      render: (t: string, r: ThreatIntelListItem) =>
        <a onClick={() => navigate(`/threats/${r.id}`)}>{t}</a> },
    { title: '等级', dataIndex: 'severity', key: 'severity',
      render: (s: string) => <Tag color={severityColors[s]}>{severityOptions.find(o => o.value === s)?.label || s}</Tag> },
    { title: '类型', dataIndex: 'threat_type', key: 'threat_type' },
    { title: '来源', dataIndex: 'source', key: 'source', ellipsis: true },
    { title: '状态', dataIndex: 'status', key: 'status', render: (s: string) => <Tag>{s}</Tag> },
    { title: 'IOC数', dataIndex: 'ioc_count', key: 'ioc_count', width: 80 },
    { title: '标签', dataIndex: 'tags', key: 'tags', render: (ts: TagType[]) =>
      ts?.map(t => <Tag key={t.id} color={t.color}>{t.name}</Tag>) },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
  ]

  return (
    <Card
      title="威胁情报列表"
      extra={
        <Space>
          <Button icon={<PlusOutlined />} type="primary" onClick={() => navigate('/threats/new')}>
            新增情报
          </Button>
          <Button icon={<ExportOutlined />} onClick={handleExport}>导出</Button>
        </Space>
      }
    >
      {/* Filters */}
      <Row gutter={[12, 12]} style={{ marginBottom: 16 }}>
        <Col xs={24} sm={8}>
          <Input
            prefix={<SearchOutlined />}
            placeholder="搜索标题/描述"
            allowClear
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          />
        </Col>
        <Col xs={12} sm={4}>
          <Select
            placeholder="等级" allowClear style={{ width: '100%' }}
            options={severityOptions}
            onChange={(v) => { setFilters(f => ({ ...f, severity: v })); setPage(1) }}
          />
        </Col>
        <Col xs={12} sm={4}>
          <Select
            placeholder="类型" allowClear style={{ width: '100%' }}
            onChange={(v) => { setFilters(f => ({ ...f, threat_type: v })); setPage(1) }}
          />
        </Col>
        <Col xs={12} sm={4}>
          <Select
            placeholder="状态" allowClear style={{ width: '100%' }}
            onChange={(v) => { setFilters(f => ({ ...f, status: v })); setPage(1) }}
          />
        </Col>
        <Col xs={12} sm={4}>
          <DatePicker.RangePicker
            style={{ width: '100%' }}
            onChange={(dates) => {
              if (dates) {
                setFilters(f => ({
                  ...f,
                  created_after: dates[0]?.toISOString(),
                  created_before: dates[1]?.toISOString(),
                }))
              }
            }}
          />
        </Col>
      </Row>

      {/* Batch Actions */}
      {selectedIds.length > 0 && (
        <Space style={{ marginBottom: 12 }}>
          <Button danger icon={<DeleteOutlined />} onClick={handleBatchDelete}>
            批量删除 ({selectedIds.length})
          </Button>
          <Button onClick={() => { setTagModalOpen(true); setSelectedTagIds([]) }}>
            批量修改标签 ({selectedIds.length})
          </Button>
        </Space>
      )}

      <Table
        dataSource={data}
        columns={columns}
        rowKey="id"
        loading={loading}
        rowSelection={{
          selectedRowKeys: selectedIds,
          onChange: (keys) => setSelectedIds(keys as string[]),
        }}
        pagination={{
          current: page, pageSize, total,
          onChange: (p, ps) => { setPage(p); setPageSize(ps) },
          showSizeChanger: true, pageSizeOptions: ['10', '20', '50'],
          showTotal: (t) => `共 ${t} 条`,
        }}
        size="middle"
      />

      <Modal
        title="批量修改标签"
        open={tagModalOpen}
        onCancel={() => setTagModalOpen(false)}
        onOk={async () => {
          if (selectedTagIds.length === 0) {
            message.warning('请选择标签')
            return
          }
          try {
            await threatsApi.batchTag(selectedIds, selectedTagIds)
            message.success('标签已更新')
            setTagModalOpen(false)
            setSelectedIds([])
            fetchData()
          } catch {
            message.error('标签更新失败')
          }
        }}
      >
        <Form.Item label="选择标签">
          <Select
            mode="multiple"
            placeholder="请选择标签"
            value={selectedTagIds}
            onChange={setSelectedTagIds}
            options={tags.map(t => ({ label: t.name, value: t.id }))}
          />
        </Form.Item>
      </Modal>
    </Card>
  )
}

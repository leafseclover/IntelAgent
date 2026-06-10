/** File import page with drag-and-drop upload. */
import React, { useState } from 'react'
import { Card, Upload, Select, Button, Table, Alert as AntAlert, message, Space } from 'antd'
import { InboxOutlined, DownloadOutlined } from '@ant-design/icons'
import { collectorApi } from '@/services/api'
import type { ImportTask } from '@/types'

const { Dragger } = Upload

export const ImportPage: React.FC = () => {
  const [fileType, setFileType] = useState<string>('csv')
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<ImportTask | null>(null)
  const [history, setHistory] = useState<ImportTask[]>([])

  const fetchHistory = async () => {
    try {
      const res = await collectorApi.importTasks()
      setHistory(res.data.data?.results || res.data.data || [])
    } catch { /* ignore */ }
  }

  const handleUpload = async (file: File) => {
    setUploading(true)
    setResult(null)
    const formData = new FormData()
    formData.append('file', file)
    formData.append('file_type', fileType)
    try {
      const res = await collectorApi.import(formData)
      setResult(res.data.data)
      message.success('文件已上传，后台处理中...')
      fetchHistory()
    } catch {
      message.error('上传失败')
    } finally {
      setUploading(false)
    }
    return false // Prevent default upload
  }

  const historyColumns = [
    { title: '文件名', dataIndex: 'file', key: 'file', ellipsis: true },
    { title: '类型', dataIndex: 'file_type', key: 'file_type' },
    { title: '状态', dataIndex: 'status', key: 'status' },
    { title: '成功', dataIndex: 'success_rows', key: 'success_rows' },
    { title: '失败', dataIndex: 'failed_rows', key: 'failed_rows' },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', width: 160 },
  ]

  return (
    <div>
      <Card title="情报导入">
        <Space style={{ marginBottom: 16 }}>
          <Select
            value={fileType} onChange={setFileType}
            options={[
              { label: 'CSV', value: 'csv' },
              { label: 'JSON', value: 'json' },
              { label: 'Excel', value: 'xlsx' },
            ]}
          />
          <Button icon={<DownloadOutlined />}
            onClick={() => window.open(`/api/v1/collector/templates/${fileType}/`)}>
            下载模板
          </Button>
        </Space>

        <Dragger
          accept={`.${fileType}`}
          beforeUpload={handleUpload}
          showUploadList={false}
          disabled={uploading}
        >
          <p className="ant-upload-drag-icon"><InboxOutlined /></p>
          <p className="ant-upload-text">点击或拖拽文件到此区域上传</p>
          <p className="ant-upload-hint">支持 CSV、JSON、Excel 格式，单文件最大 50MB</p>
        </Dragger>

        {result && (
          <AntAlert
            style={{ marginTop: 16 }}
            type={result.status === 'failed' ? 'warning' : 'info'}
            message={`导入任务已创建: 共 ${result.total_rows} 条, 成功 ${result.success_rows} 条, 失败 ${result.failed_rows} 条`}
            showIcon
          />
        )}
      </Card>

      <Card title="导入历史" style={{ marginTop: 16 }}>
        <Table
          dataSource={history} columns={historyColumns} rowKey="id"
          pagination={{ pageSize: 10 }} size="small"
        />
      </Card>
    </div>
  )
}

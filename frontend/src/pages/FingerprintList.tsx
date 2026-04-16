import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Row, Col, Card, Button, Space, Tag, message, Spin, Modal } from 'antd'
import { PlusOutlined, CheckCircleOutlined, EyeOutlined } from '@ant-design/icons'
import { getBaseFingerprintsAPI, getFingerprintDetailAPI } from '../api/fingerprints'
import type { BaseFingerprint, FingerprintDetail } from '../types'
import dayjs from 'dayjs'

const FingerprintList = () => {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [fingerprints, setFingerprints] = useState<BaseFingerprint[]>([])
  const [detailModalVisible, setDetailModalVisible] = useState(false)
  const [selectedDetail, setSelectedDetail] = useState<FingerprintDetail | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)

  useEffect(() => {
    fetchFingerprints()
  }, [])

  const fetchFingerprints = async () => {
    setLoading(true)
    try {
      const data = await getBaseFingerprintsAPI()
      setFingerprints(data)
    } catch (error: any) {
      message.error('获取指纹列表失败：' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  const handleVerify = (fingerprintId: number) => {
    navigate(`/verify/${fingerprintId}`)
  }

  const handleAddNew = () => {
    navigate('/add')
  }

  const handleShowDetail = async (fingerprintId: number) => {
    setDetailLoading(true)
    setDetailModalVisible(true)
    try {
      const detail = await getFingerprintDetailAPI(fingerprintId)
      setSelectedDetail(detail)
    } catch (error: any) {
      message.error('获取指纹详情失败：' + (error.response?.data?.detail || error.message))
      setDetailModalVisible(false)
    } finally {
      setDetailLoading(false)
    }
  }

  return (
    <div>
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1 style={{ margin: 0 }}>基准指纹库</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          size="large"
          onClick={handleAddNew}
        >
          新增指纹
        </Button>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '50px 0' }}>
          <Spin size="large" tip="加载中..." />
        </div>
      ) : (
        <Row gutter={[16, 16]}>
          {fingerprints.map((fp) => (
            <Col xs={24} sm={24} md={12} lg={12} xl={12} key={fp.id}>
              <Card
                title={
                  <Space>
                    <CheckCircleOutlined style={{ color: '#52c41a' }} />
                    {fp.model_name}
                  </Space>
                }
                extra={<Tag color="blue">{fp.vendor}</Tag>}
                hoverable
              >
                <p><strong>模型ID：</strong>{fp.model_id}</p>
                <p><strong>版本：</strong>{fp.version || '未知'}</p>
                <p><strong>探针数：</strong>{fp.probe_count}</p>
                <p><strong>创建时间：</strong>{dayjs(fp.created_at).format('YYYY-MM-DD HH:mm')}</p>

                <Space style={{ marginTop: 16 }}>
                  <Button
                    type="primary"
                    onClick={() => handleVerify(fp.id)}
                  >
                    验证此指纹
                  </Button>
                  <Button
                    icon={<EyeOutlined />}
                    onClick={() => handleShowDetail(fp.id)}
                  >
                    查看详情
                  </Button>
                </Space>
              </Card>
            </Col>
          ))}
        </Row>
      )}

      {fingerprints.length === 0 && !loading && (
        <div style={{ textAlign: 'center', padding: '100px 0' }}>
          <p style={{ fontSize: 16, color: '#999' }}>
            暂无基准指纹，请点击"新增指纹"按钮添加
          </p>
        </div>
      )}

      {/* 指纹详情 Modal */}
      <Modal
        title="指纹详情"
        open={detailModalVisible}
        onCancel={() => setDetailModalVisible(false)}
        footer={null}
        width={800}
      >
        {detailLoading ? (
          <div style={{ textAlign: 'center', padding: '50px 0' }}>
            <Spin tip="加载详情..." />
          </div>
        ) : selectedDetail ? (
          <div>
            <h3>模型信息</h3>
            <p><strong>模型名：</strong>{selectedDetail.model.model_name}</p>
            <p><strong>供应商：</strong>{selectedDetail.model.vendor}</p>
            <p><strong>端点：</strong><code>{selectedDetail.model.endpoint}</code></p>
            <p><strong>版本：</strong>{selectedDetail.model.version || '未知'}</p>

            <h3 style={{ marginTop: 24 }}>指纹数据（{selectedDetail.fingerprints.length}个探针）</h3>
            {selectedDetail.fingerprints.slice(0, 3).map((fp, idx) => (
              <Card key={idx} size="small" style={{ marginBottom: 8 }}>
                <p><strong>探针：</strong>{fp.probe_id} ({fp.probe_category})</p>
                <p><strong>返回：</strong><code>{fp.response}</code></p>
                <p><strong>Token数：</strong>{fp.token_count}</p>
              </Card>
            ))}
            {selectedDetail.fingerprints.length > 3 && (
              <p style={{ color: '#999' }}>...还有 {selectedDetail.fingerprints.length - 3} 个探针</p>
            )}
          </div>
        ) : null}
      </Modal>
    </div>
  )
}

export default FingerprintList

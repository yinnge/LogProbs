import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Form, Input, Button, message, Progress, Result, Space } from 'antd'
import { ArrowLeftOutlined, DownloadOutlined } from '@ant-design/icons'
import { getFingerprintDetailAPI, verifyFingerprintAPI } from '../api/fingerprints'
import type { FingerprintDetail, VerifyResponse } from '../types'
import CostStatistics from '../components/CostStatistics'
import ComparisonResult from '../components/ComparisonResult'

const VerifyFingerprint = () => {
  const { fingerprintId } = useParams<{ fingerprintId: string }>()
  const navigate = useNavigate()
  const [form] = Form.useForm()

  const [baseFingerprint, setBaseFingerprint] = useState<FingerprintDetail | null>(null)
  const [loading, setLoading] = useState(false)
  const [verifying, setVerifying] = useState(false)
  const [result, setResult] = useState<VerifyResponse | null>(null)

  useEffect(() => {
    if (fingerprintId) {
      fetchBaseFingerprint(parseInt(fingerprintId))
    }
  }, [fingerprintId])

  const fetchBaseFingerprint = async (id: number) => {
    setLoading(true)
    try {
      const detail = await getFingerprintDetailAPI(id)
      setBaseFingerprint(detail)
      form.setFieldsValue({
        model_name: detail.model.model_id,
      })
    } catch (error: any) {
      message.error('获取基准指纹失败：' + (error.response?.data?.detail || error.message))
      navigate('/')
    } finally {
      setLoading(false)
    }
  }

  const handleVerify = async (values: any) => {
    if (!fingerprintId) return

    setVerifying(true)
    setResult(null)

    try {
      const response = await verifyFingerprintAPI({
        fingerprint_id: parseInt(fingerprintId),
        model_name: values.model_name,
        url: values.url,
        api_key: values.api_key,
      })

      setResult(response)

      if (response.success) {
        message.success('验证完成！')
      } else {
        message.error('验证失败：' + response.error)
      }
    } catch (error: any) {
      message.error('验证请求失败：' + (error.response?.data?.detail || error.message))
    } finally {
      setVerifying(false)
    }
  }

  const handleDownloadReport = () => {
    if (!result || !result.success) return

    const report = `# 模型指纹验证报告

## 基准指纹
- 模型: ${baseFingerprint?.model.model_name}
- 供应商: ${baseFingerprint?.model.vendor}
- 版本: ${baseFingerprint?.model.version}

## 对比结果
- JS散度: ${result.comparison?.js_divergence.toFixed(6)}
- 相似度: ${result.comparison?.similarity_level}
- 匹配度: ${result.comparison?.match_percentage}
- 结论: ${result.comparison?.conclusion}

## 费用统计
- 调用次数: ${result.cost_stats?.call_count}
- 总费用: $${result.cost_stats?.total_cost_usd.toFixed(6)}
- 单次费用: $${result.cost_stats?.cost_per_call_usd.toFixed(6)}

## 探针详情
${result.probe_details?.map(p => `- ${p.probe_id}: JS=${p.js_divergence.toFixed(6)}, Token匹配=${p.match ? '✓' : '✗'}`).join('\n')}
`

    const blob = new Blob([report], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `fingerprint-verify-report-${Date.now()}.md`
    a.click()
    URL.revokeObjectURL(url)
    message.success('报告已下载')
  }

  if (loading) {
    return <div>加载中...</div>
  }

  if (!baseFingerprint) {
    return <div>未找到基准指纹</div>
  }

  return (
    <div>
      <Button
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate('/')}
        style={{ marginBottom: 16 }}
      >
        返回列表
      </Button>

      <Card title={`验证模型: ${baseFingerprint.model.model_name}`}>
        <p><strong>基准供应商：</strong>{baseFingerprint.model.vendor}</p>
        <p><strong>基准端点：</strong><code>{baseFingerprint.model.endpoint}</code></p>

        <Form
          form={form}
          layout="vertical"
          onFinish={handleVerify}
          style={{ marginTop: 24 }}
        >
          <Form.Item
            label="待验证的模型名称"
            name="model_name"
            tooltip="留空则使用基准指纹的模型ID"
          >
            <Input placeholder={baseFingerprint.model.model_id} />
          </Form.Item>

          <Form.Item
            label="API URL"
            name="url"
            rules={[{ required: true, message: '请输入API URL' }]}
          >
            <Input placeholder="http://10.10.10.113:12346/v1" />
          </Form.Item>

          <Form.Item
            label="API Key"
            name="api_key"
            rules={[{ required: true, message: '请输入API Key' }]}
          >
            <Input.Password placeholder="sk-xxx" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" loading={verifying} size="large">
              开始验证
            </Button>
          </Form.Item>
        </Form>

        {verifying && (
          <Card style={{ marginTop: 16 }}>
            <Progress percent={100} status="active" />
            <p style={{ textAlign: 'center', marginTop: 8 }}>
              正在调用10个标准探针提取指纹，请稍候...
            </p>
          </Card>
        )}

        {result && result.success && result.comparison && result.cost_stats && result.probe_details && (
          <div style={{ marginTop: 16 }}>
            <ComparisonResult
              jsDivergence={result.comparison.js_divergence}
              similarityLevel={result.comparison.similarity_level}
              matchPercentage={result.comparison.match_percentage}
              conclusion={result.comparison.conclusion}
              probeDetails={result.probe_details}
            />

            <CostStatistics costStats={result.cost_stats} />

            <div style={{ marginTop: 16, textAlign: 'center' }}>
              <Space>
                <Button
                  icon={<DownloadOutlined />}
                  onClick={handleDownloadReport}
                >
                  下载详细报告
                </Button>
                <Button onClick={() => navigate('/')}>
                  返回列表
                </Button>
              </Space>
            </div>
          </div>
        )}

        {result && !result.success && (
          <Result
            status="error"
            title="验证失败"
            subTitle={result.error}
            extra={
              <Button onClick={() => setResult(null)}>重试</Button>
            }
          />
        )}
      </Card>
    </div>
  )
}

export default VerifyFingerprint

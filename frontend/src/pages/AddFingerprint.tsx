import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Steps, Form, Input, Button, Space, message,
  Timeline, Tag, Progress, Alert, Table, Radio, Result, Tooltip
} from 'antd'
import { ArrowLeftOutlined, PlusOutlined, MinusCircleOutlined, CheckCircleOutlined, CloseCircleOutlined, SearchOutlined, LoadingOutlined } from '@ant-design/icons'
import { extractMultiVendorAPI, saveBaselineFingerprintAPI, checkLogProbsSupportAPI } from '../api/fingerprints'
import type { VendorConfig, ExtractMultiResponse, VendorComparison, CheckLogProbsResponse } from '../types'

const { Step } = Steps

const AddFingerprint = () => {
  const navigate = useNavigate()
  const [form] = Form.useForm()

  const [current, setCurrent] = useState(0)
  const [vendors, setVendors] = useState<VendorConfig[]>([])
  const [extracting, setExtracting] = useState(false)
  const [extractResult, setExtractResult] = useState<ExtractMultiResponse | null>(null)
  const [selectedVendor, setSelectedVendor] = useState<number | null>(null)
  const [saving, setSaving] = useState(false)

  // LogProbs 检测状态
  const [logprobsChecking, setLogprobsChecking] = useState<{ [key: number]: boolean }>({})
  const [logprobsResults, setLogprobsResults] = useState<{ [key: number]: CheckLogProbsResponse }>({})

  // 检测 LogProbs 支持
  const handleCheckLogProbs = async (index: number) => {
    const values = form.getFieldValue(['vendors', index])
    if (!values?.model_name || !values?.url || !values?.api_key) {
      message.warning('请先填写模型名称、API URL 和 API Key')
      return
    }

    setLogprobsChecking(prev => ({ ...prev, [index]: true }))
    try {
      const result = await checkLogProbsSupportAPI({
        model_name: values.model_name,
        url: values.url,
        api_key: values.api_key,
      })
      setLogprobsResults(prev => ({ ...prev, [index]: result }))

      if (result.supports_logprobs) {
        message.success('该模型支持 LogProbs')
      } else {
        message.warning(result.message || '该模型不支持 LogProbs')
      }
    } catch (error: any) {
      message.error('检测失败：' + (error.response?.data?.detail || error.message))
      setLogprobsResults(prev => ({
        ...prev,
        [index]: {
          success: false,
          supports_logprobs: false,
          message: '检测失败',
          error: error.response?.data?.detail || error.message,
        }
      }))
    } finally {
      setLogprobsChecking(prev => ({ ...prev, [index]: false }))
    }
  }

  // 获取 LogProbs 检测结果的显示内容
  const renderLogProbsResult = (index: number) => {
    const result = logprobsResults[index]
    if (!result) return null

    if (result.supports_logprobs) {
      return (
        <Alert
          type="success"
          showIcon
          icon={<CheckCircleOutlined />}
          message="支持 LogProbs"
          description={
            result.sample_response && (
              <div style={{ marginTop: 8 }}>
                <div><strong>示例响应：</strong>{result.sample_response}</div>
                {result.sample_logprobs && result.sample_logprobs.length > 0 && (
                  <div style={{ marginTop: 4 }}>
                    <strong>首个 Token：</strong>
                    <code>{result.sample_logprobs[0].token}</code>
                    <span style={{ marginLeft: 8, color: '#888' }}>
                      (概率: {(result.sample_logprobs[0].probability * 100).toFixed(1)}%)
                    </span>
                  </div>
                )}
              </div>
            )
          }
          style={{ marginTop: 8 }}
        />
      )
    } else {
      return (
        <Alert
          type="warning"
          showIcon
          icon={<CloseCircleOutlined />}
          message="不支持 LogProbs"
          description={result.error || result.message}
          style={{ marginTop: 8 }}
        />
      )
    }
  }

  // 步骤1：配置厂商
  const handleStep1Submit = (values: any) => {
    setVendors(values.vendors)
    setCurrent(1)
    startExtraction(values.vendors)
  }

  // 步骤2：提取并对比
  const startExtraction = async (vendorList: VendorConfig[]) => {
    setExtracting(true)
    try {
      const response = await extractMultiVendorAPI({ vendors: vendorList })
      setExtractResult(response)

      if (response.success) {
        message.success('指纹提取完成！')
      } else {
        message.error('提取失败：' + response.error)
      }
    } catch (error: any) {
      message.error('提取请求失败：' + (error.response?.data?.detail || error.message))
    } finally {
      setExtracting(false)
    }
  }

  // 步骤3：保存基准指纹
  const handleSaveBaseline = async () => {
    if (selectedVendor === null || !extractResult || !extractResult.fingerprints) return

    setSaving(true)
    const selectedFingerprint = extractResult.fingerprints[selectedVendor]

    try {
      await saveBaselineFingerprintAPI({
        vendor_name: selectedFingerprint.vendor_name,
        model_name: selectedFingerprint.model_name,
        model_id: selectedFingerprint.model_name,
        url: vendors[selectedVendor].url,
        version: new Date().toISOString().split('T')[0],
        fingerprint_data: selectedFingerprint,
      })

      message.success('基准指纹已保存！')
      setCurrent(3)
    } catch (error: any) {
      message.error('保存失败：' + (error.response?.data?.detail || error.message))
    } finally {
      setSaving(false)
    }
  }

  const comparisonColumns = [
    { title: '厂商A', dataIndex: 'vendor_a', key: 'vendor_a' },
    { title: '厂商B', dataIndex: 'vendor_b', key: 'vendor_b' },
    {
      title: 'JS散度',
      dataIndex: 'js_divergence',
      key: 'js_divergence',
      render: (val: number) => val.toFixed(6),
    },
    { title: '相似度', dataIndex: 'similarity_level', key: 'similarity_level' },
    { title: '结论', dataIndex: 'conclusion', key: 'conclusion' },
  ]

  return (
    <div>
      <Button
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate('/')}
        style={{ marginBottom: 16 }}
      >
        返回列表
      </Button>

      <Card>
        <Steps current={current} style={{ marginBottom: 24 }}>
          <Step title="配置厂商" />
          <Step title="提取指纹" />
          <Step title="保存基准" />
        </Steps>

        {/* 步骤1：配置厂商 */}
        {current === 0 && (
          <Form form={form} onFinish={handleStep1Submit} layout="vertical">
            <Form.List name="vendors" initialValue={[{}]}>
              {(fields, { add, remove }) => (
                <>
                  {fields.map((field, index) => (
                    <Card
                      key={field.key}
                      title={`厂商 ${index + 1}`}
                      size="small"
                      style={{ marginBottom: 16 }}
                      extra={
                        fields.length > 1 && (
                          <Button
                            icon={<MinusCircleOutlined />}
                            onClick={() => remove(field.name)}
                            danger
                            size="small"
                          >
                            删除
                          </Button>
                        )
                      }
                    >
                      <Form.Item
                        {...field}
                        label="厂商名称"
                        name={[field.name, 'vendor_name']}
                        rules={[{ required: true, message: '请输入厂商名称' }]}
                      >
                        <Input placeholder="DeepSeek官方" />
                      </Form.Item>

                      <Form.Item
                        {...field}
                        label="模型名称"
                        name={[field.name, 'model_name']}
                        rules={[{ required: true, message: '请输入模型名称' }]}
                      >
                        <Input placeholder="deepseek-chat" />
                      </Form.Item>

                      <Form.Item
                        {...field}
                        label="API URL"
                        name={[field.name, 'url']}
                        rules={[{ required: true, message: '请输入API URL' }]}
                      >
                        <Input placeholder="https://api.deepseek.com" />
                      </Form.Item>

                      <Form.Item
                        {...field}
                        label="API Key"
                        name={[field.name, 'api_key']}
                        rules={[{ required: true, message: '请输入API Key' }]}
                      >
                        <Input.Password placeholder="sk-xxx" />
                      </Form.Item>

                      <Form.Item label="LogProbs 支持检测">
                        <Tooltip title="检测该厂商是否支持 LogProbs 功能（指纹提取必须）">
                          <Button
                            icon={logprobsChecking[index] ? <LoadingOutlined /> : <SearchOutlined />}
                            onClick={() => handleCheckLogProbs(index)}
                            loading={logprobsChecking[index]}
                          >
                            检测 LogProbs 支持
                          </Button>
                        </Tooltip>
                        {renderLogProbsResult(index)}
                      </Form.Item>
                    </Card>
                  ))}

                  <Button
                    type="dashed"
                    onClick={() => add()}
                    block
                    icon={<PlusOutlined />}
                    style={{ marginBottom: 16 }}
                  >
                    添加厂商
                  </Button>
                </>
              )}
            </Form.List>

            <Button type="primary" htmlType="submit" size="large">
              下一步：提取指纹
            </Button>
          </Form>
        )}

        {/* 步骤2：提取并对比 */}
        {current === 1 && (
          <div>
            <Timeline>
              {vendors.map((vendor, idx) => (
                <Timeline.Item
                  key={idx}
                  color={extracting ? 'blue' : 'green'}
                  dot={extracting ? <Progress type="circle" percent={50} width={20} /> : undefined}
                >
                  <p><strong>{vendor.vendor_name}:</strong> {vendor.model_name}</p>
                  {!extracting && extractResult && (
                    <Tag color="green">指纹已提取</Tag>
                  )}
                </Timeline.Item>
              ))}
            </Timeline>

            {extracting && (
              <Alert
                message="正在提取指纹..."
                description="正在串行调用所有厂商的API，每个厂商需调用10个探针，请耐心等待"
                type="info"
                showIcon
              />
            )}

            {!extracting && extractResult && extractResult.success && (
              <div style={{ marginTop: 24 }}>
                <Card title="对比结果">
                  {vendors.length === 1 ? (
                    <Alert type="info" message="仅一个厂商，跳过对比" showIcon />
                  ) : extractResult.comparisons && (
                    <>
                      <Table
                        dataSource={extractResult.comparisons}
                        columns={comparisonColumns}
                        pagination={false}
                        size="small"
                        rowKey={(record: VendorComparison) => `${record.vendor_a}-${record.vendor_b}`}
                      />

                      {extractResult.all_same ? (
                        <Alert
                          type="success"
                          message="✓ 所有厂商指纹一致"
                          description="可以选择任一厂商作为基准"
                          showIcon
                          style={{ marginTop: 16 }}
                        />
                      ) : (
                        <Alert
                          type="warning"
                          message="✗ 检测到不同模型"
                          description="各厂商的指纹不一致，无法录入基准库"
                          showIcon
                          style={{ marginTop: 16 }}
                        />
                      )}
                    </>
                  )}

                  {extractResult.all_same && (
                    <Button
                      type="primary"
                      onClick={() => setCurrent(2)}
                      style={{ marginTop: 16 }}
                    >
                      下一步：选择基准厂商
                    </Button>
                  )}
                </Card>

                <Card title="费用统计" style={{ marginTop: 16 }}>
                  <p><strong>总费用：</strong>${extractResult.total_cost_usd?.toFixed(6)}</p>
                </Card>
              </div>
            )}
          </div>
        )}

        {/* 步骤3：选择基准厂商 */}
        {current === 2 && extractResult && extractResult.fingerprints && (
          <Card title="选择基准厂商">
            <Radio.Group
              onChange={(e) => setSelectedVendor(e.target.value)}
              value={selectedVendor}
              style={{ width: '100%' }}
            >
              <Space direction="vertical" style={{ width: '100%' }}>
                {extractResult.fingerprints.map((fp, idx) => (
                  <Radio key={idx} value={idx}>
                    <Space>
                      <Tag>{fp.vendor_name}</Tag>
                      <span>{fp.model_name}</span>
                      <span>({vendors[idx].url})</span>
                    </Space>
                  </Radio>
                ))}
              </Space>
            </Radio.Group>

            <Button
              type="primary"
              onClick={handleSaveBaseline}
              disabled={selectedVendor === null}
              loading={saving}
              style={{ marginTop: 24 }}
              size="large"
            >
              保存为基准指纹
            </Button>
          </Card>
        )}

        {/* 完成 */}
        {current === 3 && (
          <Result
            status="success"
            title="基准指纹已保存！"
            subTitle="可以在列表中查看新添加的指纹"
            extra={[
              <Button type="primary" onClick={() => navigate('/')}>
                返回指纹列表
              </Button>,
              <Button onClick={() => { setCurrent(0); form.resetFields(); setExtractResult(null); }}>
                继续新增
              </Button>,
            ]}
          />
        )}
      </Card>
    </div>
  )
}

export default AddFingerprint

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card, Table, Button, Space, Modal, Form, Input, InputNumber,
  message, Popconfirm, Typography, Tag, Tooltip
} from 'antd'
import {
  ArrowLeftOutlined, PlusOutlined, EditOutlined, DeleteOutlined,
  QuestionCircleOutlined
} from '@ant-design/icons'
import {
  getPricingListAPI,
  createPricingAPI,
  updatePricingAPI,
  deletePricingAPI
} from '../api/pricing'
import type { ModelPricing, CreatePricingRequest, UpdatePricingRequest } from '../types'

const { Title, Text } = Typography

const PricingManagement = () => {
  const navigate = useNavigate()
  const [form] = Form.useForm()

  const [loading, setLoading] = useState(false)
  const [pricingList, setPricingList] = useState<ModelPricing[]>([])
  const [modalVisible, setModalVisible] = useState(false)
  const [editingPricing, setEditingPricing] = useState<ModelPricing | null>(null)
  const [submitting, setSubmitting] = useState(false)

  // 加载价格列表
  const loadPricingList = async () => {
    setLoading(true)
    try {
      const data = await getPricingListAPI()
      setPricingList(data)
    } catch (error: any) {
      message.error('加载价格列表失败：' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadPricingList()
  }, [])

  // 打开新增弹窗
  const handleAdd = () => {
    setEditingPricing(null)
    form.resetFields()
    form.setFieldsValue({ currency: 'USD' })
    setModalVisible(true)
  }

  // 打开编辑弹窗
  const handleEdit = (record: ModelPricing) => {
    setEditingPricing(record)
    form.setFieldsValue({
      model_pattern: record.model_pattern,
      input_price_per_1m: record.input_price_per_1m,
      output_price_per_1m: record.output_price_per_1m,
      currency: record.currency,
      notes: record.notes,
    })
    setModalVisible(true)
  }

  // 删除
  const handleDelete = async (id: number) => {
    try {
      await deletePricingAPI(id)
      message.success('删除成功')
      loadPricingList()
    } catch (error: any) {
      message.error('删除失败：' + (error.response?.data?.detail || error.message))
    }
  }

  // 提交表单
  const handleSubmit = async (values: any) => {
    setSubmitting(true)
    try {
      if (editingPricing) {
        // 更新
        const updateData: UpdatePricingRequest = {
          model_pattern: values.model_pattern,
          input_price_per_1m: values.input_price_per_1m,
          output_price_per_1m: values.output_price_per_1m,
          currency: values.currency,
          notes: values.notes,
        }
        await updatePricingAPI(editingPricing.id, updateData)
        message.success('更新成功')
      } else {
        // 新增
        const createData: CreatePricingRequest = {
          model_pattern: values.model_pattern,
          input_price_per_1m: values.input_price_per_1m,
          output_price_per_1m: values.output_price_per_1m,
          currency: values.currency,
          notes: values.notes,
        }
        await createPricingAPI(createData)
        message.success('新增成功')
      }
      setModalVisible(false)
      loadPricingList()
    } catch (error: any) {
      message.error('操作失败：' + (error.response?.data?.detail || error.message))
    } finally {
      setSubmitting(false)
    }
  }

  const columns = [
    {
      title: '模式',
      dataIndex: 'model_pattern',
      key: 'model_pattern',
      render: (text: string) => (
        <Space>
          <code style={{ background: '#f5f5f5', padding: '2px 6px', borderRadius: 4 }}>
            {text}
          </code>
          {text === 'default' && <Tag color="blue">默认</Tag>}
          {text.includes('*') && <Tag color="green">通配符</Tag>}
        </Space>
      )
    },
    {
      title: (
        <Space>
          输入价格
          <Tooltip title="每百万 Token 的价格（USD）">
            <QuestionCircleOutlined style={{ color: '#999' }} />
          </Tooltip>
        </Space>
      ),
      dataIndex: 'input_price_per_1m',
      key: 'input_price_per_1m',
      render: (val: number) => `$${val.toFixed(3)}/1M`,
      align: 'right' as const,
    },
    {
      title: (
        <Space>
          输出价格
          <Tooltip title="每百万 Token 的价格（USD）">
            <QuestionCircleOutlined style={{ color: '#999' }} />
          </Tooltip>
        </Space>
      ),
      dataIndex: 'output_price_per_1m',
      key: 'output_price_per_1m',
      render: (val: number) => `$${val.toFixed(3)}/1M`,
      align: 'right' as const,
    },
    {
      title: '备注',
      dataIndex: 'notes',
      key: 'notes',
      render: (text: string) => text || '-',
      ellipsis: true,
    },
    {
      title: '更新时间',
      dataIndex: 'updated_at',
      key: 'updated_at',
      render: (text: string) => new Date(text).toLocaleString('zh-CN'),
      width: 180,
    },
    {
      title: '操作',
      key: 'action',
      width: 120,
      render: (_: any, record: ModelPricing) => (
        <Space>
          <Button
            type="link"
            icon={<EditOutlined />}
            onClick={() => handleEdit(record)}
            size="small"
          >
            编辑
          </Button>
          {record.model_pattern !== 'default' && (
            <Popconfirm
              title="确定删除该价格配置？"
              onConfirm={() => handleDelete(record.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="link" danger icon={<DeleteOutlined />} size="small">
                删除
              </Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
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
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
          <Title level={4} style={{ margin: 0 }}>
            模型价格管理
          </Title>
          <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
            新增价格
          </Button>
        </div>

        <div style={{ marginBottom: 16, padding: 12, background: '#f5f5f5', borderRadius: 4 }}>
          <Text type="secondary">
            <strong>匹配规则说明：</strong>
            <br />
            1. <strong>精确匹配</strong>：模型名称与模式完全一致（如 <code>deepseek-chat</code>）
            <br />
            2. <strong>通配符匹配</strong>：支持 <code>*</code> 通配符（如 <code>qwen3-*</code> 匹配所有 qwen3 开头的模型）
            <br />
            3. <strong>包含匹配</strong>：模式是模型名称的子串
            <br />
            4. <strong>默认价格</strong>：当无法匹配时使用 <code>default</code> 价格
          </Text>
        </div>

        <Table
          dataSource={pricingList}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={false}
        />
      </Card>

      <Modal
        title={editingPricing ? '编辑价格配置' : '新增价格配置'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        destroyOnClose
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Form.Item
            name="model_pattern"
            label="模型模式"
            rules={[{ required: true, message: '请输入模型模式' }]}
            extra="如 deepseek-chat 或 qwen3-* (支持通配符)"
          >
            <Input placeholder="deepseek-chat" disabled={editingPricing?.model_pattern === 'default'} />
          </Form.Item>

          <Form.Item
            name="input_price_per_1m"
            label="输入价格 ($/1M tokens)"
            rules={[{ required: true, message: '请输入输入价格' }]}
          >
            <InputNumber
              min={0}
              step={0.01}
              precision={3}
              style={{ width: '100%' }}
              placeholder="0.14"
            />
          </Form.Item>

          <Form.Item
            name="output_price_per_1m"
            label="输出价格 ($/1M tokens)"
            rules={[{ required: true, message: '请输入输出价格' }]}
          >
            <InputNumber
              min={0}
              step={0.01}
              precision={3}
              style={{ width: '100%' }}
              placeholder="0.28"
            />
          </Form.Item>

          <Form.Item
            name="currency"
            label="货币"
            initialValue="USD"
          >
            <Input disabled />
          </Form.Item>

          <Form.Item
            name="notes"
            label="备注"
          >
            <Input.TextArea rows={2} placeholder="可选备注信息" />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => setModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit" loading={submitting}>
                {editingPricing ? '更新' : '新增'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default PricingManagement

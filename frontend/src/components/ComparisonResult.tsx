import { Card, Alert, Table, Tag } from 'antd'
import type { ProbeComparisonDetail } from '../types'

interface Props {
  jsDivergence: number
  similarityLevel: string
  matchPercentage: string
  conclusion: string
  probeDetails: ProbeComparisonDetail[]
}

const ComparisonResult = ({
  jsDivergence,
  similarityLevel,
  matchPercentage,
  conclusion,
  probeDetails,
}: Props) => {
  const alertType = jsDivergence < 0.005 ? 'success' : jsDivergence < 0.02 ? 'info' : 'warning'

  const columns = [
    {
      title: '探针ID',
      dataIndex: 'probe_id',
      key: 'probe_id',
    },
    {
      title: '类别',
      dataIndex: 'probe_category',
      key: 'probe_category',
    },
    {
      title: 'JS散度',
      dataIndex: 'js_divergence',
      key: 'js_divergence',
      render: (value: number) => value.toFixed(6),
      sorter: (a: ProbeComparisonDetail, b: ProbeComparisonDetail) =>
        a.js_divergence - b.js_divergence,
    },
    {
      title: '基准首Token',
      dataIndex: 'first_token_base',
      key: 'first_token_base',
      render: (text: string) => <code>{text}</code>,
    },
    {
      title: '测试首Token',
      dataIndex: 'first_token_test',
      key: 'first_token_test',
      render: (text: string) => <code>{text}</code>,
    },
    {
      title: 'Token匹配',
      dataIndex: 'match',
      key: 'match',
      render: (match: boolean) => (
        <Tag color={match ? 'green' : 'red'}>
          {match ? '✓ 匹配' : '✗ 不匹配'}
        </Tag>
      ),
    },
  ]

  return (
    <Card title="📊 对比结果" style={{ marginTop: 16 }}>
      <Alert
        type={alertType}
        message={`相似度：${similarityLevel}`}
        description={
          <>
            <p><strong>JS散度：</strong>{jsDivergence.toFixed(6)}</p>
            <p><strong>匹配度：</strong>{matchPercentage}</p>
            <p><strong>结论：</strong>{conclusion}</p>
          </>
        }
        showIcon
        style={{ marginBottom: 16 }}
      />

      <Table
        dataSource={probeDetails}
        columns={columns}
        rowKey="probe_id"
        pagination={false}
        size="small"
      />
    </Card>
  )
}

export default ComparisonResult

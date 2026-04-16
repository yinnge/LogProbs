import { Card, Descriptions } from 'antd'
import type { CostStatistics as CostStatsType } from '../types'

interface Props {
  costStats: CostStatsType
}

const CostStatistics = ({ costStats }: Props) => {
  return (
    <Card title="💰 费用统计" style={{ marginTop: 16 }}>
      <Descriptions bordered column={2}>
        <Descriptions.Item label="调用次数">
          {costStats.call_count} 次
        </Descriptions.Item>
        <Descriptions.Item label="总 Token">
          {costStats.total_tokens.toLocaleString()}
        </Descriptions.Item>
        <Descriptions.Item label="输入 Token">
          {costStats.input_tokens.toLocaleString()}
        </Descriptions.Item>
        <Descriptions.Item label="输出 Token">
          {costStats.output_tokens.toLocaleString()}
        </Descriptions.Item>
        <Descriptions.Item label="输入费用">
          ${costStats.input_cost_usd.toFixed(6)}
        </Descriptions.Item>
        <Descriptions.Item label="输出费用">
          ${costStats.output_cost_usd.toFixed(6)}
        </Descriptions.Item>
        <Descriptions.Item label="单次费用">
          ${costStats.cost_per_call_usd.toFixed(6)}
        </Descriptions.Item>
        <Descriptions.Item label="总费用">
          <span style={{ fontSize: '16px', fontWeight: 'bold', color: '#1890ff' }}>
            ${costStats.total_cost_usd.toFixed(6)}
          </span>
        </Descriptions.Item>
      </Descriptions>

      <Descriptions bordered column={2} style={{ marginTop: 16 }}>
        <Descriptions.Item label="模型价格（输入/百万Token）">
          ${costStats.model_pricing.input_price_per_1m.toFixed(2)}
        </Descriptions.Item>
        <Descriptions.Item label="模型价格（输出/百万Token）">
          ${costStats.model_pricing.output_price_per_1m.toFixed(2)}
        </Descriptions.Item>
      </Descriptions>
    </Card>
  )
}

export default CostStatistics

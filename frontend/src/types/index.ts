/**
 * TypeScript 类型定义
 */

// 基准指纹
export interface BaseFingerprint {
  id: number;
  model_name: string;
  model_id: string;
  vendor: string;
  version?: string;
  probe_count: number;
  created_at: string;
}

// 指纹详情
export interface FingerprintDetail {
  model: {
    id: number;
    model_name: string;
    model_id: string;
    vendor: string;
    endpoint: string;
    version?: string;
    created_at: string;
  };
  fingerprints: ProbeFingerprint[];
}

export interface ProbeFingerprint {
  probe_id: string;
  probe_category: string;
  response: string;
  token_count: number;
  tokens: TokenData[];
}

export interface TokenData {
  token: string;
  logprob: number;
  probability: number;
  top_logprobs: {
    token: string;
    logprob: number;
    probability: number;
  }[];
}

// 验证请求和响应
export interface VerifyRequest {
  fingerprint_id: number;
  model_name?: string;
  url: string;
  api_key: string;
}

export interface VerifyResponse {
  success: boolean;
  comparison?: {
    js_divergence: number;
    similarity_level: string;
    match_percentage: string;
    conclusion: string;
  };
  cost_stats?: CostStatistics;
  probe_details?: ProbeComparisonDetail[];
  error?: string;
}

export interface CostStatistics {
  call_count: number;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  input_cost_usd: number;
  output_cost_usd: number;
  total_cost_usd: number;
  cost_per_call_usd: number;
  model_pricing: {
    input_price_per_1m: number;
    output_price_per_1m: number;
  };
}

export interface ProbeComparisonDetail {
  probe_id: string;
  probe_category: string;
  js_divergence: number;
  first_token_base: string;
  first_token_test: string;
  match: boolean;
}

// 多厂商提取
export interface VendorConfig {
  vendor_name: string;
  model_name: string;
  url: string;
  api_key: string;
}

export interface ExtractMultiRequest {
  vendors: VendorConfig[];
}

export interface ExtractMultiResponse {
  success: boolean;
  fingerprints?: VendorFingerprintResult[];
  comparisons?: VendorComparison[];
  all_same?: boolean;
  total_cost_usd?: number;
  error?: string;
}

export interface VendorFingerprintResult {
  vendor_index: number;
  vendor_name: string;
  model_name: string;
  fingerprints: any[];
  cost_stats: CostStatistics;
}

export interface VendorComparison {
  vendor_a: string;
  vendor_b: string;
  js_divergence: number;
  similarity_level: string;
  conclusion: string;
}

// 保存基准指纹
export interface SaveBaselineRequest {
  vendor_name: string;
  model_name: string;
  model_id: string;
  url: string;
  version?: string;
  fingerprint_data: any;
}

export interface SaveBaselineResponse {
  success: boolean;
  fingerprint_id?: number;
  message: string;
}

// 价格管理
export interface ModelPricing {
  id: number;
  model_pattern: string;
  input_price_per_1m: number;
  output_price_per_1m: number;
  currency: string;
  notes?: string;
  created_at: string;
  updated_at: string;
}

export interface CreatePricingRequest {
  model_pattern: string;
  input_price_per_1m: number;
  output_price_per_1m: number;
  currency?: string;
  notes?: string;
}

export interface UpdatePricingRequest {
  model_pattern?: string;
  input_price_per_1m?: number;
  output_price_per_1m?: number;
  currency?: string;
  notes?: string;
}

// LogProbs 检测
export interface CheckLogProbsRequest {
  model_name: string;
  url: string;
  api_key: string;
}

export interface CheckLogProbsResponse {
  success: boolean;
  supports_logprobs: boolean;
  message: string;
  sample_response?: string;
  sample_logprobs?: any[];
  error?: string;
}

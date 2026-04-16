/**
 * 指纹 API
 */
import apiClient from './client';
import type {
  BaseFingerprint,
  FingerprintDetail,
  VerifyRequest,
  VerifyResponse,
  ExtractMultiRequest,
  ExtractMultiResponse,
  SaveBaselineRequest,
  SaveBaselineResponse,
  CheckLogProbsRequest,
  CheckLogProbsResponse,
} from '../types';

/**
 * 获取基准指纹列表
 */
export const getBaseFingerprintsAPI = async (): Promise<BaseFingerprint[]> => {
  const response = await apiClient.get('/fingerprints/base');
  return response.data;
};

/**
 * 获取指纹详情
 */
export const getFingerprintDetailAPI = async (
  fingerprintId: number
): Promise<FingerprintDetail> => {
  const response = await apiClient.get(`/fingerprints/${fingerprintId}`);
  return response.data;
};

/**
 * 验证模型指纹
 */
export const verifyFingerprintAPI = async (
  request: VerifyRequest
): Promise<VerifyResponse> => {
  const response = await apiClient.post('/fingerprints/verify', request);
  return response.data;
};

/**
 * 多厂商提取指纹
 */
export const extractMultiVendorAPI = async (
  request: ExtractMultiRequest
): Promise<ExtractMultiResponse> => {
  const response = await apiClient.post('/fingerprints/extract-multi', request);
  return response.data;
};

/**
 * 保存基准指纹
 */
export const saveBaselineFingerprintAPI = async (
  request: SaveBaselineRequest
): Promise<SaveBaselineResponse> => {
  const response = await apiClient.post('/fingerprints/save-baseline', request);
  return response.data;
};

/**
 * 检测 LogProbs 支持
 */
export const checkLogProbsSupportAPI = async (
  request: CheckLogProbsRequest
): Promise<CheckLogProbsResponse> => {
  const response = await apiClient.post('/fingerprints/check-logprobs', request);
  return response.data;
};

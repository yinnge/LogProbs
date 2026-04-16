/**
 * 价格管理 API
 */
import apiClient from './client';
import type {
  ModelPricing,
  CreatePricingRequest,
  UpdatePricingRequest,
} from '../types';

/**
 * 获取所有价格配置
 */
export const getPricingListAPI = async (): Promise<ModelPricing[]> => {
  const response = await apiClient.get('/pricing');
  return response.data;
};

/**
 * 获取单条价格配置
 */
export const getPricingAPI = async (id: number): Promise<ModelPricing> => {
  const response = await apiClient.get(`/pricing/${id}`);
  return response.data;
};

/**
 * 新增价格配置
 */
export const createPricingAPI = async (
  data: CreatePricingRequest
): Promise<ModelPricing> => {
  const response = await apiClient.post('/pricing', data);
  return response.data;
};

/**
 * 更新价格配置
 */
export const updatePricingAPI = async (
  id: number,
  data: UpdatePricingRequest
): Promise<ModelPricing> => {
  const response = await apiClient.put(`/pricing/${id}`, data);
  return response.data;
};

/**
 * 删除价格配置
 */
export const deletePricingAPI = async (id: number): Promise<void> => {
  await apiClient.delete(`/pricing/${id}`);
};

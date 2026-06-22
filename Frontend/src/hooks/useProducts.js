import { useQuery } from '@tanstack/react-query'

import { productsAPI } from '../services/api'

export const useHomepage = () =>
  useQuery({ queryKey: ['homepage'], queryFn: productsAPI.homepage })

export const useProductList = (params) =>
  useQuery({ queryKey: ['products', params], queryFn: () => productsAPI.list(params) })

export const useProductDetail = (id) =>
  useQuery({ queryKey: ['product', id], queryFn: () => productsAPI.detail(id), enabled: Boolean(id) })

export const useCategories = () =>
  useQuery({ queryKey: ['categories'], queryFn: productsAPI.categories })

export const useRecommendations = () =>
  useQuery({ queryKey: ['recommendations'], queryFn: productsAPI.recommendations })

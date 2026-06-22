import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { ordersAPI } from '../services/api'

export const useMyOrders = () =>
  useQuery({ queryKey: ['my-orders'], queryFn: ordersAPI.myOrders })

export const usePlaceOrder = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ordersAPI.place,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cart'] })
      queryClient.invalidateQueries({ queryKey: ['my-orders'] })
    },
  })
}

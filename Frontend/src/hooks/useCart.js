import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'

import { cartAPI } from '../services/api'
import { useAuthStore, useCartStore } from '../context/store'

export const useCart = () => {
  const queryClient = useQueryClient()
  const setItemCount = useCartStore((s) => s.setItemCount)
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated())

  const cartQuery = useQuery({
    queryKey: ['cart'],
    queryFn: async () => {
      const data = await cartAPI.get()
      setItemCount(data.item_count)
      return data
    },
    enabled: isAuthenticated,
  })

  const invalidate = () => queryClient.invalidateQueries({ queryKey: ['cart'] })

  const addToCart = useMutation({
    mutationFn: cartAPI.add,
    onSuccess: (data) => {
      toast.success(data.message || 'Added to cart')
      invalidate()
    },
    onError: (error) => toast.error(error.response?.data?.detail || 'Could not add to cart'),
  })

  const updateItem = useMutation({
    mutationFn: ({ itemId, quantity }) => cartAPI.update(itemId, { quantity }),
    onSuccess: invalidate,
    onError: (error) => toast.error(error.response?.data?.detail || 'Could not update cart'),
  })

  const removeItem = useMutation({
    mutationFn: (itemId) => cartAPI.remove(itemId),
    onSuccess: () => {
      toast.success('Item removed')
      invalidate()
    },
  })

  const clearCart = useMutation({
    mutationFn: cartAPI.clear,
    onSuccess: invalidate,
  })

  return { cartQuery, addToCart, updateItem, removeItem, clearCart }
}

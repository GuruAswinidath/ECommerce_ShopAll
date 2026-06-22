import { create } from 'zustand'
import { persist } from 'zustand/middleware'

const ADMIN_ROLES = ['admin', 'manager', 'super_admin']

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      refreshToken: null,

      login: (user, accessToken, refreshToken) =>
        set({ user, accessToken, refreshToken }),

      updateUser: (user) => set({ user }),

      logout: () => set({ user: null, accessToken: null, refreshToken: null }),

      isAuthenticated: () => Boolean(get().accessToken),

      isAdmin: () => ADMIN_ROLES.includes(get().user?.role),

      isSuperAdmin: () => get().user?.role === 'super_admin',
    }),
    { name: 'shopall-auth' },
  ),
)

export const useCartStore = create((set) => ({
  itemCount: 0,
  setItemCount: (count) => set({ itemCount: count }),
  increment: (by = 1) => set((state) => ({ itemCount: state.itemCount + by })),
  decrement: (by = 1) => set((state) => ({ itemCount: Math.max(0, state.itemCount - by) })),
  reset: () => set({ itemCount: 0 }),
}))

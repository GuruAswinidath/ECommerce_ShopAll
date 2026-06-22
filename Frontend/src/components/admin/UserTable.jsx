import { useState } from 'react'
import toast from 'react-hot-toast'

import { adminAPI } from '../../services/api'
import { useAuthStore } from '../../context/store'
import Badge from '../common/Badge'

const ROLES = ['customer', 'manager', 'admin', 'super_admin']

export default function UserTable({ users, onChanged }) {
  const isSuperAdmin = useAuthStore((s) => s.isSuperAdmin())
  const [busyId, setBusyId] = useState(null)

  const handleRoleChange = async (userId, role) => {
    setBusyId(userId)
    try {
      await adminAPI.updateUser(userId, { role })
      toast.success('Role updated')
      onChanged?.()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Update failed')
    } finally {
      setBusyId(null)
    }
  }

  const handleToggleActive = async (user) => {
    setBusyId(user.id)
    try {
      await adminAPI.updateUser(user.id, { is_active: !user.is_active })
      onChanged?.()
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Update failed')
    } finally {
      setBusyId(null)
    }
  }

  return (
    <table className="w-full text-left text-sm">
      <thead className="text-gray-400">
        <tr><th className="py-1">Name</th><th>Email</th><th>Role</th><th>Status</th><th></th></tr>
      </thead>
      <tbody>
        {users.map((user) => (
          <tr key={user.id} className="border-t border-gray-100">
            <td className="py-2">{user.full_name}</td>
            <td>{user.email}</td>
            <td>
              {isSuperAdmin ? (
                <select
                  value={user.role}
                  disabled={busyId === user.id}
                  onChange={(e) => handleRoleChange(user.id, e.target.value)}
                  className="rounded border border-gray-200 px-2 py-1 text-xs"
                >
                  {ROLES.map((role) => <option key={role} value={role}>{role}</option>)}
                </select>
              ) : (
                <Badge color="blue">{user.role}</Badge>
              )}
            </td>
            <td>
              <Badge color={user.is_active ? 'green' : 'red'}>{user.is_active ? 'Active' : 'Inactive'}</Badge>
            </td>
            <td>
              {isSuperAdmin && (
                <button
                  disabled={busyId === user.id}
                  onClick={() => handleToggleActive(user)}
                  className="text-xs text-brand-600 hover:underline"
                >
                  {user.is_active ? 'Deactivate' : 'Activate'}
                </button>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

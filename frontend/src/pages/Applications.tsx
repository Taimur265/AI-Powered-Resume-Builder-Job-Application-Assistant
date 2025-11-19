import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { toast } from 'react-hot-toast'
import { Plus, Briefcase, Calendar, TrendingUp, Filter } from 'lucide-react'
import { jobApi } from '../lib/api'
import { format } from 'date-fns'

const statusColors: Record<string, string> = {
  applied: 'bg-blue-100 text-blue-700',
  screening: 'bg-yellow-100 text-yellow-700',
  interview: 'bg-purple-100 text-purple-700',
  offer: 'bg-green-100 text-green-700',
  accepted: 'bg-emerald-100 text-emerald-700',
  rejected: 'bg-red-100 text-red-700'
}

export default function Applications() {
  const queryClient = useQueryClient()
  const [showAddModal, setShowAddModal] = useState(false)
  const [filterStatus, setFilterStatus] = useState('')

  const { data: applications } = useQuery({
    queryKey: ['applications', filterStatus],
    queryFn: () => jobApi.listApplications(filterStatus || undefined).then(res => res.data)
  })

  const { data: analytics } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => jobApi.getAnalytics().then(res => res.data)
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: any }) => jobApi.updateApplication(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['applications'] })
      queryClient.invalidateQueries({ queryKey: ['analytics'] })
      toast.success('Application updated')
    }
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => jobApi.createApplication(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['applications'] })
      queryClient.invalidateQueries({ queryKey: ['analytics'] })
      setShowAddModal(false)
      toast.success('Application added')
    }
  })

  const handleStatusChange = (appId: number, newStatus: string) => {
    updateMutation.mutate({ id: appId, data: { status: newStatus } })
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Application Tracker</h1>
          <p className="text-gray-600 mt-1">Track your job applications and monitor progress</p>
        </div>
        <button onClick={() => setShowAddModal(true)} className="btn btn-primary">
          <Plus className="w-4 h-4 mr-2" />
          Add Application
        </button>
      </div>

      {/* Analytics */}
      {analytics && (
        <div className="grid md:grid-cols-4 gap-4 mb-6">
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Applications</p>
                <p className="text-2xl font-bold text-gray-900">{analytics.total_applications}</p>
              </div>
              <Briefcase className="w-8 h-8 text-gray-300" />
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Response Rate</p>
                <p className="text-2xl font-bold text-green-600">{analytics.response_rate}%</p>
              </div>
              <TrendingUp className="w-8 h-8 text-green-300" />
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Interview Rate</p>
                <p className="text-2xl font-bold text-blue-600">{analytics.interview_rate}%</p>
              </div>
              <Calendar className="w-8 h-8 text-blue-300" />
            </div>
          </div>
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Offer Rate</p>
                <p className="text-2xl font-bold text-purple-600">{analytics.offer_rate}%</p>
              </div>
              <TrendingUp className="w-8 h-8 text-purple-300" />
            </div>
          </div>
        </div>
      )}

      {/* Filter */}
      <div className="card mb-6">
        <div className="flex items-center gap-3">
          <Filter className="w-4 h-4 text-gray-500" />
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="input w-auto"
          >
            <option value="">All Applications</option>
            <option value="applied">Applied</option>
            <option value="screening">Screening</option>
            <option value="interview">Interview</option>
            <option value="offer">Offer</option>
            <option value="accepted">Accepted</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
      </div>

      {/* Applications List */}
      <div className="space-y-4">
        {applications?.length > 0 ? (
          applications.map((app: any) => (
            <div key={app.id} className="card">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold text-gray-900">{app.job_title}</h3>
                  <p className="text-gray-600">{app.company_name}</p>
                  {app.location && (
                    <p className="text-sm text-gray-500">{app.location}</p>
                  )}
                </div>
                <div className="text-right">
                  <select
                    value={app.status}
                    onChange={(e) => handleStatusChange(app.id, e.target.value)}
                    className={`px-3 py-1 rounded-full text-sm font-medium ${statusColors[app.status] || 'bg-gray-100 text-gray-700'}`}
                  >
                    <option value="applied">Applied</option>
                    <option value="screening">Screening</option>
                    <option value="interview">Interview</option>
                    <option value="offer">Offer</option>
                    <option value="accepted">Accepted</option>
                    <option value="rejected">Rejected</option>
                  </select>
                  {app.applied_date && (
                    <p className="text-xs text-gray-500 mt-2">
                      Applied: {format(new Date(app.applied_date), 'MMM d, yyyy')}
                    </p>
                  )}
                </div>
              </div>

              {app.notes && (
                <p className="text-sm text-gray-600 mt-3 pt-3 border-t border-gray-100">
                  {app.notes}
                </p>
              )}

              {app.match_score && (
                <div className="mt-3 pt-3 border-t border-gray-100">
                  <p className="text-sm">
                    Match Score: <span className="font-medium text-primary-600">{app.match_score}%</span>
                  </p>
                </div>
              )}
            </div>
          ))
        ) : (
          <div className="card text-center py-12">
            <Briefcase className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-600">No applications yet</p>
            <button onClick={() => setShowAddModal(true)} className="btn btn-primary mt-3">
              Add Your First Application
            </button>
          </div>
        )}
      </div>

      {/* Add Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Add Application</h2>
            <form
              onSubmit={(e) => {
                e.preventDefault()
                const formData = new FormData(e.currentTarget)
                createMutation.mutate({
                  company_name: formData.get('company_name'),
                  job_title: formData.get('job_title'),
                  location: formData.get('location'),
                  job_url: formData.get('job_url'),
                  notes: formData.get('notes'),
                  applied_date: new Date().toISOString().split('T')[0]
                })
              }}
              className="space-y-3"
            >
              <input name="company_name" className="input" placeholder="Company Name *" required />
              <input name="job_title" className="input" placeholder="Job Title *" required />
              <input name="location" className="input" placeholder="Location" />
              <input name="job_url" className="input" placeholder="Job URL" />
              <textarea name="notes" className="input min-h-[80px]" placeholder="Notes" />

              <div className="flex justify-end gap-3 mt-4">
                <button type="button" onClick={() => setShowAddModal(false)} className="btn btn-secondary">
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={createMutation.isPending}>
                  {createMutation.isPending ? 'Adding...' : 'Add Application'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

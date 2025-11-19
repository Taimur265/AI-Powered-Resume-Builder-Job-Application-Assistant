import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { FileText, Target, Mail, MessageSquare, Plus, TrendingUp } from 'lucide-react'
import { resumeApi, jobApi } from '../lib/api'
import { useAuthStore } from '../stores/authStore'

export default function Dashboard() {
  const user = useAuthStore((state) => state.user)

  const { data: resumes } = useQuery({
    queryKey: ['resumes'],
    queryFn: () => resumeApi.list().then(res => res.data)
  })

  const { data: analytics } = useQuery({
    queryKey: ['analytics'],
    queryFn: () => jobApi.getAnalytics().then(res => res.data)
  })

  const quickActions = [
    { name: 'Create Resume', href: '/app/resume/new', icon: FileText, color: 'bg-blue-500' },
    { name: 'Tailor Resume', href: '/app/tailor', icon: Target, color: 'bg-green-500' },
    { name: 'Cover Letter', href: '/app/cover-letter', icon: Mail, color: 'bg-purple-500' },
    { name: 'Interview Prep', href: '/app/interview', icon: MessageSquare, color: 'bg-orange-500' },
  ]

  return (
    <div>
      {/* Welcome */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.full_name?.split(' ')[0]}!
        </h1>
        <p className="text-gray-600 mt-1">
          Here's an overview of your job search progress.
        </p>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {quickActions.map((action) => (
          <Link
            key={action.name}
            to={action.href}
            className="card hover:shadow-md transition-shadow text-center"
          >
            <div className={`${action.color} w-12 h-12 rounded-lg flex items-center justify-center mx-auto mb-3`}>
              <action.icon className="w-6 h-6 text-white" />
            </div>
            <p className="font-medium text-gray-900">{action.name}</p>
          </Link>
        ))}
      </div>

      {/* Stats */}
      <div className="grid md:grid-cols-4 gap-4 mb-8">
        <div className="card">
          <p className="text-sm text-gray-600">Resumes Created</p>
          <p className="text-2xl font-bold text-gray-900">{user?.resumes_created || 0}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Cover Letters</p>
          <p className="text-2xl font-bold text-gray-900">{user?.cover_letters_generated || 0}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Jobs Tailored</p>
          <p className="text-2xl font-bold text-gray-900">{user?.jobs_tailored || 0}</p>
        </div>
        <div className="card">
          <p className="text-sm text-gray-600">Applications</p>
          <p className="text-2xl font-bold text-gray-900">{analytics?.total_applications || 0}</p>
        </div>
      </div>

      {/* Recent Resumes */}
      <div className="card mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Your Resumes</h2>
          <Link to="/app/resume/new" className="btn btn-primary text-sm">
            <Plus className="w-4 h-4 mr-1" />
            New Resume
          </Link>
        </div>

        {resumes?.length > 0 ? (
          <div className="space-y-3">
            {resumes.slice(0, 5).map((resume: any) => (
              <Link
                key={resume.id}
                to={`/app/resume/${resume.id}`}
                className="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50"
              >
                <div className="flex items-center">
                  <FileText className="w-5 h-5 text-gray-400 mr-3" />
                  <div>
                    <p className="font-medium text-gray-900">{resume.name}</p>
                    <p className="text-sm text-gray-500">
                      {resume.target_job_title || 'No target role set'}
                    </p>
                  </div>
                </div>
                {resume.ats_score && (
                  <div className="text-right">
                    <p className="text-sm font-medium text-gray-900">ATS Score</p>
                    <p className={`text-lg font-bold ${
                      resume.ats_score >= 80 ? 'text-green-600' :
                      resume.ats_score >= 60 ? 'text-yellow-600' : 'text-red-600'
                    }`}>
                      {resume.ats_score}%
                    </p>
                  </div>
                )}
              </Link>
            ))}
          </div>
        ) : (
          <div className="text-center py-8">
            <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-600">No resumes yet</p>
            <Link to="/app/resume/new" className="btn btn-primary mt-3">
              Create Your First Resume
            </Link>
          </div>
        )}
      </div>

      {/* Application Analytics */}
      {analytics && analytics.total_applications > 0 && (
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Application Analytics</h2>
          <div className="grid md:grid-cols-3 gap-4">
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <TrendingUp className="w-6 h-6 text-green-600 mx-auto mb-2" />
              <p className="text-2xl font-bold text-gray-900">{analytics.response_rate}%</p>
              <p className="text-sm text-gray-600">Response Rate</p>
            </div>
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <MessageSquare className="w-6 h-6 text-blue-600 mx-auto mb-2" />
              <p className="text-2xl font-bold text-gray-900">{analytics.interview_rate}%</p>
              <p className="text-sm text-gray-600">Interview Rate</p>
            </div>
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <Target className="w-6 h-6 text-purple-600 mx-auto mb-2" />
              <p className="text-2xl font-bold text-gray-900">{analytics.offer_rate}%</p>
              <p className="text-sm text-gray-600">Offer Rate</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { toast } from 'react-hot-toast'
import { Target, CheckCircle, XCircle, ArrowRight } from 'lucide-react'
import { resumeApi, jobApi } from '../lib/api'

export default function ResumeTailor() {
  const [selectedResume, setSelectedResume] = useState<number | null>(null)
  const [jobDescription, setJobDescription] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [customizationLevel, setCustomizationLevel] = useState('medium')
  const [result, setResult] = useState<any>(null)

  const { data: resumes } = useQuery({
    queryKey: ['resumes'],
    queryFn: () => resumeApi.list().then(res => res.data)
  })

  const analyzeMutation = useMutation({
    mutationFn: (data: any) => jobApi.analyze(data),
    onSuccess: (response) => {
      toast.success('Job analyzed successfully')
    }
  })

  const tailorMutation = useMutation({
    mutationFn: (data: any) => resumeApi.tailor(data),
    onSuccess: (response) => {
      setResult(response.data)
      toast.success('Resume tailored successfully!')
    },
    onError: () => {
      toast.error('Failed to tailor resume')
    }
  })

  const handleTailor = async () => {
    if (!selectedResume || !jobDescription) {
      toast.error('Please select a resume and enter a job description')
      return
    }

    await tailorMutation.mutateAsync({
      resume_id: selectedResume,
      job_description: jobDescription,
      company_name: companyName,
      customization_level: customizationLevel
    })
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Tailor Resume to Job</h1>
        <p className="text-gray-600 mt-1">Optimize your resume for a specific job description</p>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Input Section */}
        <div className="space-y-6">
          {/* Select Resume */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Select Resume</h2>
            <select
              value={selectedResume || ''}
              onChange={(e) => setSelectedResume(Number(e.target.value))}
              className="input"
            >
              <option value="">Choose a resume</option>
              {resumes?.map((resume: any) => (
                <option key={resume.id} value={resume.id}>
                  {resume.name} {resume.is_master && '(Master)'}
                </option>
              ))}
            </select>
          </div>

          {/* Job Description */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Job Description</h2>
            <input
              type="text"
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              className="input mb-3"
              placeholder="Company Name (optional)"
            />
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              className="input min-h-[200px]"
              placeholder="Paste the full job description here..."
            />
          </div>

          {/* Customization Level */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Customization Level</h2>
            <div className="space-y-2">
              {[
                { value: 'light', label: 'Light', desc: 'Keyword optimization only' },
                { value: 'medium', label: 'Medium', desc: 'Reorder + keywords' },
                { value: 'heavy', label: 'Heavy', desc: 'Rewrite bullets + reorder + keywords' }
              ].map((option) => (
                <label key={option.value} className="flex items-start p-3 border rounded-lg cursor-pointer hover:bg-gray-50">
                  <input
                    type="radio"
                    name="level"
                    value={option.value}
                    checked={customizationLevel === option.value}
                    onChange={(e) => setCustomizationLevel(e.target.value)}
                    className="mt-1 mr-3"
                  />
                  <div>
                    <p className="font-medium text-gray-900">{option.label}</p>
                    <p className="text-sm text-gray-500">{option.desc}</p>
                  </div>
                </label>
              ))}
            </div>
          </div>

          <button
            onClick={handleTailor}
            disabled={tailorMutation.isPending || !selectedResume || !jobDescription}
            className="btn btn-primary w-full"
          >
            <Target className="w-4 h-4 mr-2" />
            {tailorMutation.isPending ? 'Tailoring...' : 'Analyze & Tailor'}
          </button>
        </div>

        {/* Results Section */}
        <div className="space-y-6">
          {result ? (
            <>
              {/* Match Score */}
              <div className="card bg-gradient-to-br from-green-50 to-emerald-50 border-green-200">
                <div className="text-center">
                  <p className="text-sm text-green-700 mb-1">Match Score Improvement</p>
                  <div className="flex items-center justify-center gap-4">
                    <div>
                      <p className="text-3xl font-bold text-gray-400">{result.original_match_score}%</p>
                      <p className="text-xs text-gray-500">Before</p>
                    </div>
                    <ArrowRight className="w-6 h-6 text-green-600" />
                    <div>
                      <p className="text-3xl font-bold text-green-600">{result.new_match_score}%</p>
                      <p className="text-xs text-green-700">After</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Keyword Analysis */}
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-3">Keyword Analysis</h3>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  {result.keyword_analysis?.map((kw: any, i: number) => (
                    <div key={i} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                      <span className="text-sm font-medium text-gray-700">{kw.keyword}</span>
                      <div className="flex items-center gap-2">
                        <span className="text-xs text-gray-500">{kw.in_jd_count}x in JD</span>
                        {kw.in_resume ? (
                          <CheckCircle className="w-4 h-4 text-green-600" />
                        ) : (
                          <XCircle className="w-4 h-4 text-red-500" />
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Requirement Matches */}
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-3">Requirement Matches</h3>
                <div className="space-y-2">
                  {result.requirement_matches?.map((req: any, i: number) => (
                    <div key={i} className="flex items-start gap-2 p-2 bg-gray-50 rounded">
                      {req.matched ? (
                        <CheckCircle className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                      ) : (
                        <XCircle className="w-4 h-4 text-red-500 mt-0.5 flex-shrink-0" />
                      )}
                      <div>
                        <p className="text-sm text-gray-700">{req.requirement}</p>
                        {req.notes && (
                          <p className="text-xs text-gray-500">{req.notes}</p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Changes Made */}
              {result.changes_made?.summary && (
                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-3">Summary Changes</h3>
                  <div className="space-y-3">
                    <div>
                      <p className="text-xs font-medium text-gray-500 mb-1">Before:</p>
                      <p className="text-sm text-gray-600 p-2 bg-red-50 rounded">{result.changes_made.summary.before}</p>
                    </div>
                    <div>
                      <p className="text-xs font-medium text-gray-500 mb-1">After:</p>
                      <p className="text-sm text-gray-700 p-2 bg-green-50 rounded">{result.changes_made.summary.after}</p>
                    </div>
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="card text-center py-12">
              <Target className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-600">Select a resume and enter a job description to see the analysis</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

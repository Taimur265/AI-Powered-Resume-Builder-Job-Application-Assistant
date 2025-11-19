import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { toast } from 'react-hot-toast'
import { Mail, Copy, Download, RefreshCw } from 'lucide-react'
import { resumeApi, coverLetterApi } from '../lib/api'

export default function CoverLetterGenerator() {
  const [selectedResume, setSelectedResume] = useState<number | null>(null)
  const [jobDescription, setJobDescription] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [jobTitle, setJobTitle] = useState('')
  const [tone, setTone] = useState('professional')
  const [length, setLength] = useState('standard')
  const [whyCompany, setWhyCompany] = useState('')
  const [whyRole, setWhyRole] = useState('')
  const [result, setResult] = useState<any>(null)

  const { data: resumes } = useQuery({
    queryKey: ['resumes'],
    queryFn: () => resumeApi.list().then(res => res.data)
  })

  const generateMutation = useMutation({
    mutationFn: (data: any) => coverLetterApi.generate(data),
    onSuccess: (response) => {
      setResult(response.data)
      toast.success('Cover letter generated!')
    },
    onError: () => {
      toast.error('Failed to generate cover letter')
    }
  })

  const handleGenerate = async () => {
    if (!selectedResume || !jobDescription || !companyName || !jobTitle) {
      toast.error('Please fill in all required fields')
      return
    }

    await generateMutation.mutateAsync({
      resume_id: selectedResume,
      job_description: jobDescription,
      company_name: companyName,
      job_title: jobTitle,
      tone,
      length,
      why_company: whyCompany || undefined,
      why_role: whyRole || undefined
    })
  }

  const copyToClipboard = () => {
    if (result?.content) {
      navigator.clipboard.writeText(result.content)
      toast.success('Copied to clipboard!')
    }
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Cover Letter Generator</h1>
        <p className="text-gray-600 mt-1">Create a personalized cover letter for your application</p>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Input Section */}
        <div className="space-y-6">
          {/* Basic Info */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Job Details</h2>
            <div className="space-y-3">
              <select
                value={selectedResume || ''}
                onChange={(e) => setSelectedResume(Number(e.target.value))}
                className="input"
              >
                <option value="">Select your resume</option>
                {resumes?.map((resume: any) => (
                  <option key={resume.id} value={resume.id}>{resume.name}</option>
                ))}
              </select>

              <input
                type="text"
                value={companyName}
                onChange={(e) => setCompanyName(e.target.value)}
                className="input"
                placeholder="Company Name *"
              />

              <input
                type="text"
                value={jobTitle}
                onChange={(e) => setJobTitle(e.target.value)}
                className="input"
                placeholder="Job Title *"
              />

              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                className="input min-h-[120px]"
                placeholder="Paste job description here *"
              />
            </div>
          </div>

          {/* Customization */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Customize</h2>
            <div className="grid grid-cols-2 gap-3 mb-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Tone</label>
                <select value={tone} onChange={(e) => setTone(e.target.value)} className="input">
                  <option value="professional">Professional</option>
                  <option value="confident">Confident</option>
                  <option value="enthusiastic">Enthusiastic</option>
                  <option value="conversational">Conversational</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Length</label>
                <select value={length} onChange={(e) => setLength(e.target.value)} className="input">
                  <option value="short">Short (200-250 words)</option>
                  <option value="standard">Standard (300-350 words)</option>
                  <option value="detailed">Detailed (400-450 words)</option>
                </select>
              </div>
            </div>

            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Why this company? (Optional)
                </label>
                <textarea
                  value={whyCompany}
                  onChange={(e) => setWhyCompany(e.target.value)}
                  className="input min-h-[60px]"
                  placeholder="What interests you about this company?"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Why this role? (Optional)
                </label>
                <textarea
                  value={whyRole}
                  onChange={(e) => setWhyRole(e.target.value)}
                  className="input min-h-[60px]"
                  placeholder="What excites you about this position?"
                />
              </div>
            </div>
          </div>

          <button
            onClick={handleGenerate}
            disabled={generateMutation.isPending}
            className="btn btn-primary w-full"
          >
            <Mail className="w-4 h-4 mr-2" />
            {generateMutation.isPending ? 'Generating...' : 'Generate Cover Letter'}
          </button>
        </div>

        {/* Result Section */}
        <div className="space-y-6">
          {result ? (
            <>
              {/* Stats */}
              <div className="card bg-gradient-to-br from-purple-50 to-indigo-50 border-purple-200">
                <div className="grid grid-cols-3 text-center">
                  <div>
                    <p className="text-2xl font-bold text-purple-600">{result.personalization_score}%</p>
                    <p className="text-xs text-purple-700">Personalization</p>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-purple-600">{result.word_count}</p>
                    <p className="text-xs text-purple-700">Words</p>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-purple-600 capitalize">{tone}</p>
                    <p className="text-xs text-purple-700">Tone</p>
                  </div>
                </div>
              </div>

              {/* Cover Letter Content */}
              <div className="card">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold text-gray-900">Generated Cover Letter</h3>
                  <div className="flex gap-2">
                    <button onClick={copyToClipboard} className="btn btn-outline text-sm py-1 px-2">
                      <Copy className="w-4 h-4" />
                    </button>
                    <button onClick={handleGenerate} className="btn btn-outline text-sm py-1 px-2">
                      <RefreshCw className="w-4 h-4" />
                    </button>
                  </div>
                </div>
                <div className="prose prose-sm max-w-none">
                  <pre className="whitespace-pre-wrap font-sans text-gray-700 bg-gray-50 p-4 rounded-lg text-sm">
                    {result.content}
                  </pre>
                </div>
              </div>

              {/* Alternative Openings */}
              {result.alternative_openings?.length > 0 && (
                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-3">Alternative Openings</h3>
                  <div className="space-y-2">
                    {result.alternative_openings.map((opening: string, i: number) => (
                      <p key={i} className="text-sm text-gray-600 p-2 bg-gray-50 rounded">
                        {i + 1}. {opening}
                      </p>
                    ))}
                  </div>
                </div>
              )}

              {/* Achievements Highlighted */}
              {result.achievements_highlighted?.length > 0 && (
                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-3">Achievements Highlighted</h3>
                  <ul className="list-disc list-inside text-sm text-gray-600 space-y-1">
                    {result.achievements_highlighted.map((ach: string, i: number) => (
                      <li key={i}>{ach}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          ) : (
            <div className="card text-center py-12">
              <Mail className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-600">Fill in the job details to generate your cover letter</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

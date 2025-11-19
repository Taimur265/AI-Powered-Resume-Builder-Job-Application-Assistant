import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { toast } from 'react-hot-toast'
import { MessageSquare, ChevronDown, ChevronUp, Star, AlertTriangle } from 'lucide-react'
import { resumeApi, interviewApi } from '../lib/api'

export default function InterviewPrep() {
  const [selectedResume, setSelectedResume] = useState<number | null>(null)
  const [jobDescription, setJobDescription] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [interviewType, setInterviewType] = useState('behavioral')
  const [result, setResult] = useState<any>(null)
  const [expandedQuestion, setExpandedQuestion] = useState<number | null>(null)

  const { data: resumes } = useQuery({
    queryKey: ['resumes'],
    queryFn: () => resumeApi.list().then(res => res.data)
  })

  const prepMutation = useMutation({
    mutationFn: (data: any) => interviewApi.prepare(data),
    onSuccess: (response) => {
      setResult(response.data)
      toast.success('Interview prep guide generated!')
    },
    onError: () => {
      toast.error('Failed to generate interview prep')
    }
  })

  const handleGenerate = async () => {
    if (!selectedResume || !jobDescription) {
      toast.error('Please select a resume and enter a job description')
      return
    }

    await prepMutation.mutateAsync({
      resume_id: selectedResume,
      job_description: jobDescription,
      interview_type: interviewType,
      company_name: companyName || undefined
    })
  }

  const toggleQuestion = (index: number) => {
    setExpandedQuestion(expandedQuestion === index ? null : index)
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Interview Preparation</h1>
        <p className="text-gray-600 mt-1">Get AI-generated questions and suggested answers</p>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Input Section */}
        <div className="space-y-6">
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Interview Details</h2>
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
                placeholder="Company Name (optional)"
              />

              <select
                value={interviewType}
                onChange={(e) => setInterviewType(e.target.value)}
                className="input"
              >
                <option value="phone">Phone Screen</option>
                <option value="behavioral">Behavioral Interview</option>
                <option value="technical">Technical Interview</option>
                <option value="case-study">Case Study</option>
                <option value="panel">Panel Interview</option>
                <option value="final">Final Round</option>
              </select>

              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                className="input min-h-[150px]"
                placeholder="Paste job description here..."
              />
            </div>

            <button
              onClick={handleGenerate}
              disabled={prepMutation.isPending}
              className="btn btn-primary w-full mt-4"
            >
              <MessageSquare className="w-4 h-4 mr-2" />
              {prepMutation.isPending ? 'Generating...' : 'Generate Prep Guide'}
            </button>
          </div>

          {/* Quick Reference */}
          {result && (
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-3">Quick Reference</h3>

              {result.key_numbers?.length > 0 && (
                <div className="mb-4">
                  <p className="text-xs font-medium text-gray-500 mb-2">KEY NUMBERS</p>
                  <ul className="text-sm text-gray-700 space-y-1">
                    {result.key_numbers.map((num: string, i: number) => (
                      <li key={i}>• {num}</li>
                    ))}
                  </ul>
                </div>
              )}

              {result.key_achievements?.length > 0 && (
                <div>
                  <p className="text-xs font-medium text-gray-500 mb-2">KEY ACHIEVEMENTS</p>
                  <ul className="text-sm text-gray-700 space-y-1">
                    {result.key_achievements.map((ach: string, i: number) => (
                      <li key={i}>• {ach}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Questions Section */}
        <div className="lg:col-span-2 space-y-4">
          {result ? (
            <>
              {/* Header */}
              <div className="card bg-gradient-to-br from-orange-50 to-amber-50 border-orange-200">
                <div className="grid grid-cols-3 text-center">
                  <div>
                    <p className="text-2xl font-bold text-orange-600">{result.questions?.length || 0}</p>
                    <p className="text-xs text-orange-700">Questions</p>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-orange-600 capitalize">{interviewType}</p>
                    <p className="text-xs text-orange-700">Type</p>
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-orange-600">{result.estimated_duration}</p>
                    <p className="text-xs text-orange-700">Duration</p>
                  </div>
                </div>
              </div>

              {/* Questions List */}
              <div className="space-y-3">
                {result.questions?.map((q: any, index: number) => (
                  <div key={index} className="card">
                    <button
                      onClick={() => toggleQuestion(index)}
                      className="w-full text-left"
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <span className={`px-2 py-0.5 text-xs rounded ${
                              q.category === 'opener' ? 'bg-blue-100 text-blue-700' :
                              q.category === 'behavioral' ? 'bg-green-100 text-green-700' :
                              q.category === 'technical' ? 'bg-purple-100 text-purple-700' :
                              'bg-gray-100 text-gray-700'
                            }`}>
                              {q.category}
                            </span>
                            <span className="text-xs text-gray-500">{q.likelihood}% likely</span>
                            {q.is_gap_alert && (
                              <AlertTriangle className="w-4 h-4 text-yellow-500" />
                            )}
                          </div>
                          <p className="font-medium text-gray-900">{q.question}</p>
                        </div>
                        {expandedQuestion === index ? (
                          <ChevronUp className="w-5 h-5 text-gray-400 flex-shrink-0" />
                        ) : (
                          <ChevronDown className="w-5 h-5 text-gray-400 flex-shrink-0" />
                        )}
                      </div>
                    </button>

                    {expandedQuestion === index && (
                      <div className="mt-4 pt-4 border-t border-gray-100">
                        {/* Suggested Answer */}
                        <div className="mb-4">
                          <p className="text-xs font-medium text-gray-500 mb-2">SUGGESTED ANSWER</p>
                          <p className="text-sm text-gray-700 bg-gray-50 p-3 rounded">{q.suggested_answer}</p>
                        </div>

                        {/* Why It Works */}
                        {q.why_it_works?.length > 0 && (
                          <div className="mb-4">
                            <p className="text-xs font-medium text-gray-500 mb-2">WHY IT WORKS</p>
                            <ul className="text-sm text-gray-600 space-y-1">
                              {q.why_it_works.map((why: string, i: number) => (
                                <li key={i} className="flex items-start gap-2">
                                  <Star className="w-3 h-3 text-yellow-500 mt-1 flex-shrink-0" />
                                  {why}
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {/* Practice Tips */}
                        {q.practice_tips?.length > 0 && (
                          <div className="mb-4">
                            <p className="text-xs font-medium text-gray-500 mb-2">PRACTICE TIPS</p>
                            <ul className="text-sm text-gray-600 space-y-1">
                              {q.practice_tips.map((tip: string, i: number) => (
                                <li key={i}>• {tip}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                        {/* Bridging Strategy for Gap Alerts */}
                        {q.is_gap_alert && q.bridging_strategy && (
                          <div className="bg-yellow-50 p-3 rounded">
                            <p className="text-xs font-medium text-yellow-800 mb-1">BRIDGING STRATEGY</p>
                            <p className="text-sm text-yellow-900">{q.bridging_strategy}</p>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>

              {/* Questions to Ask */}
              {result.questions_to_ask?.length > 0 && (
                <div className="card">
                  <h3 className="font-semibold text-gray-900 mb-3">Questions to Ask the Interviewer</h3>
                  <div className="space-y-3">
                    {result.questions_to_ask.map((q: any, i: number) => (
                      <div key={i} className="p-3 bg-gray-50 rounded">
                        <p className="text-sm font-medium text-gray-900">{q.question}</p>
                        <p className="text-xs text-gray-500 mt-1">Why it's good: {q.why_good}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="card text-center py-12">
              <MessageSquare className="w-12 h-12 text-gray-300 mx-auto mb-3" />
              <p className="text-gray-600">Enter interview details to generate your preparation guide</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

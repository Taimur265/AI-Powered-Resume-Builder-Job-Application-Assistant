import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm, useFieldArray } from 'react-hook-form'
import { useMutation } from '@tanstack/react-query'
import { toast } from 'react-hot-toast'
import { Plus, Trash2, Sparkles, Download } from 'lucide-react'
import { resumeApi } from '../lib/api'

interface ResumeForm {
  name: string
  personal_info: {
    full_name: string
    email: string
    phone: string
    location: string
    linkedin_url: string
    portfolio_url: string
    professional_title: string
  }
  target_job_title: string
  experience_level: string
  industry: string
  career_situation: string
  professional_summary: string
  work_experience: Array<{
    company: string
    title: string
    location: string
    start_date: string
    end_date: string
    responsibilities: string
    achievements: string
    tools_technologies: string[]
  }>
  education: Array<{
    degree: string
    institution: string
    year: string
    gpa: string
  }>
  skills: {
    technical: string[]
    soft: string[]
    certifications: string[]
  }
}

const experienceLevels = ['Entry Level', 'Mid Level', 'Senior', 'Executive']
const industries = [
  'Technology', 'Finance', 'Healthcare', 'Marketing', 'Engineering',
  'Education', 'Consulting', 'Manufacturing', 'Retail', 'Government'
]
const careerSituations = [
  'Currently Employed', 'Recently Laid Off', 'Career Changer',
  'Fresh Graduate', 'Returning After Gap', 'Freelancer'
]

export default function ResumeBuilder() {
  const navigate = useNavigate()
  const [optimizeResult, setOptimizeResult] = useState<any>(null)

  const { register, control, handleSubmit, watch, formState: { errors } } = useForm<ResumeForm>({
    defaultValues: {
      name: 'My Resume',
      work_experience: [{ company: '', title: '', location: '', start_date: '', end_date: '', responsibilities: '', achievements: '', tools_technologies: [] }],
      education: [{ degree: '', institution: '', year: '', gpa: '' }],
      skills: { technical: [], soft: [], certifications: [] }
    }
  })

  const { fields: expFields, append: appendExp, remove: removeExp } = useFieldArray({
    control,
    name: 'work_experience'
  })

  const { fields: eduFields, append: appendEdu, remove: removeEdu } = useFieldArray({
    control,
    name: 'education'
  })

  const createMutation = useMutation({
    mutationFn: (data: any) => resumeApi.create(data),
    onSuccess: (response) => {
      toast.success('Resume created successfully!')
      return response.data.id
    },
    onError: () => {
      toast.error('Failed to create resume')
    }
  })

  const optimizeMutation = useMutation({
    mutationFn: (resumeId: number) => resumeApi.optimize({ resume_id: resumeId }),
    onSuccess: (response) => {
      setOptimizeResult(response.data)
      toast.success('Resume optimized!')
    },
    onError: () => {
      toast.error('Failed to optimize resume')
    }
  })

  const onSubmit = async (data: ResumeForm) => {
    // Parse skills from comma-separated strings
    const formattedData = {
      ...data,
      skills: {
        technical: typeof data.skills.technical === 'string'
          ? (data.skills.technical as string).split(',').map(s => s.trim()).filter(Boolean)
          : data.skills.technical,
        soft: typeof data.skills.soft === 'string'
          ? (data.skills.soft as string).split(',').map(s => s.trim()).filter(Boolean)
          : data.skills.soft,
        certifications: typeof data.skills.certifications === 'string'
          ? (data.skills.certifications as string).split(',').map(s => s.trim()).filter(Boolean)
          : data.skills.certifications,
        languages: []
      }
    }

    const result = await createMutation.mutateAsync(formattedData)
    if (result) {
      await optimizeMutation.mutateAsync(result.id)
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Resume Builder</h1>
        <p className="text-gray-600 mt-1">Create your ATS-optimized resume</p>
      </div>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Resume Name */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Resume Details</h2>
          <input
            {...register('name', { required: true })}
            className="input"
            placeholder="Resume name (e.g., Software Engineer Resume)"
          />
        </div>

        {/* Personal Information */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Personal Information</h2>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
              <input {...register('personal_info.full_name', { required: true })} className="input" placeholder="Muhammad Taimur" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Professional Title</label>
              <input {...register('personal_info.professional_title')} className="input" placeholder="Financial Analyst" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
              <input {...register('personal_info.email', { required: true })} type="email" className="input" placeholder="email@example.com" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
              <input {...register('personal_info.phone')} className="input" placeholder="+92-XXX-XXXXXXX" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Location</label>
              <input {...register('personal_info.location')} className="input" placeholder="Karachi, Pakistan" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">LinkedIn URL</label>
              <input {...register('personal_info.linkedin_url')} className="input" placeholder="linkedin.com/in/username" />
            </div>
          </div>
        </div>

        {/* Career Context */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Career Context</h2>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Target Job Title</label>
              <input {...register('target_job_title')} className="input" placeholder="Senior Financial Analyst" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Experience Level</label>
              <select {...register('experience_level')} className="input">
                <option value="">Select level</option>
                {experienceLevels.map(level => (
                  <option key={level} value={level.toLowerCase()}>{level}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Industry</label>
              <select {...register('industry')} className="input">
                <option value="">Select industry</option>
                {industries.map(ind => (
                  <option key={ind} value={ind.toLowerCase()}>{ind}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Career Situation</label>
              <select {...register('career_situation')} className="input">
                <option value="">Select situation</option>
                {careerSituations.map(sit => (
                  <option key={sit} value={sit.toLowerCase().replace(/ /g, '-')}>{sit}</option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Professional Summary */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Professional Summary</h2>
          <textarea
            {...register('professional_summary')}
            className="input min-h-[100px]"
            placeholder="Write a brief summary of your professional background and key achievements..."
          />
        </div>

        {/* Work Experience */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Work Experience</h2>
            <button
              type="button"
              onClick={() => appendExp({ company: '', title: '', location: '', start_date: '', end_date: '', responsibilities: '', achievements: '', tools_technologies: [] })}
              className="btn btn-outline text-sm"
            >
              <Plus className="w-4 h-4 mr-1" />
              Add Experience
            </button>
          </div>

          {expFields.map((field, index) => (
            <div key={field.id} className="border border-gray-200 rounded-lg p-4 mb-4">
              <div className="flex justify-between mb-3">
                <h3 className="font-medium text-gray-900">Position {index + 1}</h3>
                {expFields.length > 1 && (
                  <button type="button" onClick={() => removeExp(index)} className="text-red-600 hover:text-red-700">
                    <Trash2 className="w-4 h-4" />
                  </button>
                )}
              </div>
              <div className="grid md:grid-cols-2 gap-3">
                <input {...register(`work_experience.${index}.company`)} className="input" placeholder="Company Name" />
                <input {...register(`work_experience.${index}.title`)} className="input" placeholder="Job Title" />
                <input {...register(`work_experience.${index}.start_date`)} className="input" placeholder="Start Date (e.g., Jan 2020)" />
                <input {...register(`work_experience.${index}.end_date`)} className="input" placeholder="End Date (or Present)" />
              </div>
              <textarea
                {...register(`work_experience.${index}.responsibilities`)}
                className="input mt-3 min-h-[80px]"
                placeholder="Describe your responsibilities..."
              />
              <textarea
                {...register(`work_experience.${index}.achievements`)}
                className="input mt-3 min-h-[80px]"
                placeholder="Key achievements (AI will help quantify these)..."
              />
            </div>
          ))}
        </div>

        {/* Education */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Education</h2>
            <button
              type="button"
              onClick={() => appendEdu({ degree: '', institution: '', year: '', gpa: '' })}
              className="btn btn-outline text-sm"
            >
              <Plus className="w-4 h-4 mr-1" />
              Add Education
            </button>
          </div>

          {eduFields.map((field, index) => (
            <div key={field.id} className="border border-gray-200 rounded-lg p-4 mb-4">
              <div className="flex justify-between mb-3">
                <h3 className="font-medium text-gray-900">Education {index + 1}</h3>
                {eduFields.length > 1 && (
                  <button type="button" onClick={() => removeEdu(index)} className="text-red-600 hover:text-red-700">
                    <Trash2 className="w-4 h-4" />
                  </button>
                )}
              </div>
              <div className="grid md:grid-cols-2 gap-3">
                <input {...register(`education.${index}.degree`)} className="input" placeholder="Degree (e.g., BS Finance)" />
                <input {...register(`education.${index}.institution`)} className="input" placeholder="Institution Name" />
                <input {...register(`education.${index}.year`)} className="input" placeholder="Year (e.g., 2020)" />
                <input {...register(`education.${index}.gpa`)} className="input" placeholder="GPA (optional)" />
              </div>
            </div>
          ))}
        </div>

        {/* Skills */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Skills</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Technical Skills</label>
              <input
                {...register('skills.technical' as any)}
                className="input"
                placeholder="Python, Excel, SQL, Financial Modeling (comma-separated)"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Soft Skills</label>
              <input
                {...register('skills.soft' as any)}
                className="input"
                placeholder="Communication, Leadership, Problem Solving (comma-separated)"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Certifications</label>
              <input
                {...register('skills.certifications' as any)}
                className="input"
                placeholder="CFA, ACCA, PMP (comma-separated)"
              />
            </div>
          </div>
        </div>

        {/* Submit */}
        <div className="flex justify-end space-x-3">
          <button type="button" onClick={() => navigate('/app')} className="btn btn-secondary">
            Cancel
          </button>
          <button
            type="submit"
            disabled={createMutation.isPending || optimizeMutation.isPending}
            className="btn btn-primary"
          >
            <Sparkles className="w-4 h-4 mr-2" />
            {createMutation.isPending ? 'Creating...' : optimizeMutation.isPending ? 'Optimizing...' : 'Create & Optimize'}
          </button>
        </div>
      </form>

      {/* Optimization Results */}
      {optimizeResult && (
        <div className="card mt-6 bg-green-50 border-green-200">
          <h2 className="text-lg font-semibold text-green-900 mb-4">Optimization Results</h2>

          <div className="mb-4">
            <p className="text-sm text-green-700">ATS Compatibility Score</p>
            <p className="text-3xl font-bold text-green-900">{optimizeResult.ats_score}/100</p>
          </div>

          <div className="mb-4">
            <p className="text-sm font-medium text-green-900 mb-2">Improvements Made:</p>
            <ul className="list-disc list-inside text-green-700 text-sm space-y-1">
              {optimizeResult.improvements_made?.map((imp: string, i: number) => (
                <li key={i}>{imp}</li>
              ))}
            </ul>
          </div>

          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <p className="text-sm font-medium text-green-900 mb-2">Keywords Added:</p>
              <div className="flex flex-wrap gap-1">
                {optimizeResult.keywords_present?.map((kw: string, i: number) => (
                  <span key={i} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                    {kw}
                  </span>
                ))}
              </div>
            </div>
            <div>
              <p className="text-sm font-medium text-yellow-900 mb-2">Recommended to Add:</p>
              <div className="flex flex-wrap gap-1">
                {optimizeResult.keywords_missing?.map((kw: string, i: number) => (
                  <span key={i} className="px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded">
                    {kw}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

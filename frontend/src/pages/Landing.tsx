import { Link } from 'react-router-dom'
import { FileText, Target, Mail, MessageSquare, BarChart3, Sparkles } from 'lucide-react'

const features = [
  {
    icon: FileText,
    title: 'Smart Resume Builder',
    description: 'Create ATS-optimized resumes with AI-powered content enhancement and keyword optimization.'
  },
  {
    icon: Target,
    title: 'Job Description Analyzer',
    description: 'Analyze job postings and automatically tailor your resume to match requirements.'
  },
  {
    icon: Mail,
    title: 'Cover Letter Generator',
    description: 'Generate personalized cover letters that connect your experience to job requirements.'
  },
  {
    icon: MessageSquare,
    title: 'Interview Preparation',
    description: 'Get AI-generated interview questions with suggested answers based on your experience.'
  },
  {
    icon: BarChart3,
    title: 'Application Tracker',
    description: 'Track all your applications, monitor progress, and gain insights into your job search.'
  },
  {
    icon: Sparkles,
    title: 'AI-Powered Optimization',
    description: 'Transform weak bullet points into quantified achievements that impress recruiters.'
  }
]

export default function Landing() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-primary-50 to-white">
      {/* Header */}
      <header className="px-6 py-4">
        <nav className="max-w-7xl mx-auto flex items-center justify-between">
          <h1 className="text-2xl font-bold text-primary-600">AI Resume Builder</h1>
          <div className="space-x-4">
            <Link to="/login" className="text-gray-600 hover:text-gray-900">
              Sign In
            </Link>
            <Link to="/register" className="btn btn-primary">
              Get Started
            </Link>
          </div>
        </nav>
      </header>

      {/* Hero */}
      <section className="px-6 py-20 text-center">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-5xl font-bold text-gray-900 mb-6">
            Build Your Perfect Resume with AI
          </h2>
          <p className="text-xl text-gray-600 mb-8">
            Create ATS-optimized resumes, tailored cover letters, and ace your interviews with our AI-powered job application assistant.
          </p>
          <div className="flex justify-center gap-4">
            <Link to="/register" className="btn btn-primary text-lg px-8 py-3">
              Start Building for Free
            </Link>
            <Link to="/login" className="btn btn-outline text-lg px-8 py-3">
              Sign In
            </Link>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="px-6 py-20">
        <div className="max-w-7xl mx-auto">
          <h3 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Everything You Need to Land Your Dream Job
          </h3>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature) => (
              <div key={feature.title} className="card">
                <feature.icon className="w-10 h-10 text-primary-600 mb-4" />
                <h4 className="text-xl font-semibold text-gray-900 mb-2">{feature.title}</h4>
                <p className="text-gray-600">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="px-6 py-20 bg-primary-600">
        <div className="max-w-4xl mx-auto text-center">
          <h3 className="text-3xl font-bold text-white mb-4">
            Ready to Transform Your Job Search?
          </h3>
          <p className="text-primary-100 mb-8">
            Join thousands of job seekers who have optimized their resumes and landed their dream jobs.
          </p>
          <Link to="/register" className="btn bg-white text-primary-600 hover:bg-primary-50 text-lg px-8 py-3">
            Get Started Free
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="px-6 py-8 bg-gray-900">
        <div className="max-w-7xl mx-auto text-center text-gray-400">
          <p>&copy; 2024 AI Resume Builder. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}

import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'
import Layout from './components/Layout'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import ResumeBuilder from './pages/ResumeBuilder'
import ResumeTailor from './pages/ResumeTailor'
import CoverLetterGenerator from './pages/CoverLetterGenerator'
import InterviewPrep from './pages/InterviewPrep'
import Applications from './pages/Applications'

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" />
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route path="/app" element={<PrivateRoute><Layout /></PrivateRoute>}>
        <Route index element={<Dashboard />} />
        <Route path="resume/new" element={<ResumeBuilder />} />
        <Route path="resume/:id" element={<ResumeBuilder />} />
        <Route path="tailor" element={<ResumeTailor />} />
        <Route path="cover-letter" element={<CoverLetterGenerator />} />
        <Route path="interview" element={<InterviewPrep />} />
        <Route path="applications" element={<Applications />} />
      </Route>
    </Routes>
  )
}

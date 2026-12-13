import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import Sidebar from '../components/dashboard/Sidebar'
import apiClient from '../lib/apiClient'

const AVAILABLE_COMPANIES = [
  { name: 'Amazon', description: 'E-commerce and cloud computing' },
  { name: 'Google', description: 'Search, cloud, and consumer tech' },
  { name: 'Microsoft', description: 'Enterprise software and cloud' },
  { name: 'Meta', description: 'Social platforms and AR/VR' },
  { name: 'Goldman Sachs', description: 'Investment banking and fintech' },
  { name: 'Uber', description: 'Ride-sharing and logistics' },
  { name: 'Salesforce', description: 'Enterprise SaaS and CRM' },
  { name: 'Atlassian', description: 'Developer and team collaboration tools' },
  { name: 'Flipkart', description: 'E-commerce at India scale' },
]

const PRESET_ROLES = [
  'Software Engineer',
  'AI / ML Engineer',
  'Backend Engineer',
  'Frontend Engineer',
  'Full-Stack Developer',
  'Data Scientist',
  'DevOps / Cloud Engineer',
]

function CompanySelectPage() {
  const location = useLocation()
  const navigate = useNavigate()
  const { resumeText } = location.state || {}

  const [selectedCompany, setSelectedCompany] = useState(null)
  const [customCompany, setCustomCompany] = useState('')
  const [selectedRole, setSelectedRole] = useState('Software Engineer')
  const [customRole, setCustomRole] = useState('')
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState('')

  const effectiveCompany = customCompany.trim() || selectedCompany
  const effectiveRole = customRole.trim() || selectedRole

  const handleSelectPresetCompany = (name) => {
    setSelectedCompany(name)
    setCustomCompany('')
  }

  const handleCustomCompanyChange = (e) => {
    setCustomCompany(e.target.value)
    if (e.target.value.trim()) {
      setSelectedCompany(null)
    }
  }

  const handleSelectPresetRole = (role) => {
    setSelectedRole(role)
    setCustomRole('')
  }

  const handleCustomRoleChange = (e) => {
    setCustomRole(e.target.value)
  }

  const handleStart = async () => {
    if (!resumeText) {
      setError('Resume text missing — please go back and upload your resume again.')
      return
    }
    if (!effectiveCompany) {
      setError('Please select or enter a company first.')
      return
    }
    if (!effectiveRole) {
      setError('Please select or enter a target role.')
      return
    }

    setStarting(true)
    setError('')

    try {
      const response = await apiClient.post('/api/v1/interview/start-voice', {
        resume_text: resumeText,
        company_name: effectiveCompany,
        target_role: effectiveRole,
      })

      navigate('/interview-room', { state: { ...response.data } })
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not start the interview.')
    } finally {
      setStarting(false)
    }
  }

  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 p-8 bg-bg-base min-h-screen">
        <h1 className="text-2xl font-bold text-text-primary mb-1">Choose company & role</h1>
        <p className="text-text-secondary mb-8">
          Questions will be tailored to your resume, target role, and live company interview context
        </p>

        {/* Role selection */}
        <section className="max-w-2xl mb-8">
          <h2 className="text-sm font-semibold text-text-primary mb-3">1. Target role</h2>
          <div className="flex flex-wrap gap-2 mb-3">
            {PRESET_ROLES.map((role) => {
              const active = !customRole.trim() && selectedRole === role
              return (
                <button
                  key={role}
                  type="button"
                  onClick={() => handleSelectPresetRole(role)}
                  className={`px-3.5 py-1.5 rounded-full text-sm border transition-colors ${
                    active
                      ? 'border-accent bg-accent-soft text-accent font-medium'
                      : 'border-border bg-bg-card text-text-secondary hover:text-text-primary hover:bg-bg-card-hover'
                  }`}
                >
                  {role}
                </button>
              )
            })}
          </div>
          <input
            type="text"
            value={customRole}
            onChange={handleCustomRoleChange}
            placeholder="Or enter a specific role (e.g. Quant Analyst, SRE, Research Intern)"
            className="w-full bg-bg-card border border-border rounded-lg px-3.5 py-2.5 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-accent"
          />
        </section>

        {/* Company selection */}
        <section className="max-w-2xl mb-6">
          <h2 className="text-sm font-semibold text-text-primary mb-3">2. Target company</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-4">
            {AVAILABLE_COMPANIES.map((company) => (
              <button
                key={company.name}
                type="button"
                onClick={() => handleSelectPresetCompany(company.name)}
                className={`text-left p-4 rounded-xl border transition-colors ${
                  !customCompany.trim() && selectedCompany === company.name
                    ? 'border-accent bg-accent-soft'
                    : 'border-border bg-bg-card hover:bg-bg-card-hover'
                }`}
              >
                <p className="text-text-primary font-semibold">{company.name}</p>
                <p className="text-text-secondary text-xs mt-1">{company.description}</p>
              </button>
            ))}
          </div>

          <input
            type="text"
            value={customCompany}
            onChange={handleCustomCompanyChange}
            placeholder="Or enter any company (e.g. NVIDIA, Stripe, Zerodha, OpenAI) — powered by Tavily search"
            className="w-full bg-bg-card border border-border rounded-lg px-3.5 py-2.5 text-sm text-text-primary placeholder:text-text-secondary focus:outline-none focus:border-accent"
          />
        </section>

        {error && <p className="text-red-400 text-sm mb-4">{error}</p>}

        <button
          onClick={handleStart}
          disabled={starting || !effectiveCompany || !effectiveRole}
          className="bg-accent text-accent-text font-semibold rounded-lg px-6 py-2.5 hover:opacity-90 transition-opacity disabled:opacity-50"
        >
          {starting ? 'Preparing your interview...' : 'Start interview'}
        </button>
      </main>
    </div>
  )
}

export default CompanySelectPage

import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/dashboard/Sidebar'
import ResumeUploader from '../components/resume/ResumeUploader'
import ResumePreview from '../components/resume/ResumePreview'
import apiClient from '../lib/apiClient'

function ResumeUploadPage() {
  const navigate = useNavigate()
  const [resumeData, setResumeData] = useState(null)
  const [resumeText, setResumeText] = useState('')
  const [pdfUrl, setPdfUrl] = useState('')
  const [filename, setFilename] = useState('')
  const [checkingExisting, setCheckingExisting] = useState(true)
  const [hasExisting, setHasExisting] = useState(false)
  const localBlobUrlRef = useRef(null)

  const revokeLocalBlob = () => {
    if (localBlobUrlRef.current) {
      URL.revokeObjectURL(localBlobUrlRef.current)
      localBlobUrlRef.current = null
    }
  }

  useEffect(() => {
    apiClient.get('/api/v1/resume/current')
      .then((res) => {
        if (res.data) {
          setResumeData(res.data.structured_data)
          setResumeText(res.data.extracted_text)
          setPdfUrl(res.data.cloudinary_url || '')
          setFilename(res.data.filename || 'resume.pdf')
          setHasExisting(true)
        }
      })
      .catch(() => {
        // No existing resume — fine, just show the upload form
      })
      .finally(() => setCheckingExisting(false))

    return () => revokeLocalBlob()
  }, [])

  const handleUploadComplete = (data, localPdfUrl) => {
    revokeLocalBlob()
    if (localPdfUrl) {
      localBlobUrlRef.current = localPdfUrl
    }
    setResumeData(data)
    setResumeText(data.extracted_text || '')
    setPdfUrl(localPdfUrl || data.cloudinary_url || '')
    setFilename(data.filename || 'resume.pdf')
    setHasExisting(true)
  }

  const handleContinue = () => {
    navigate('/company-select', { state: { resumeData, resumeText } })
  }

  const handleUploadNew = () => {
    revokeLocalBlob()
    setHasExisting(false)
    setResumeData(null)
    setResumeText('')
    setPdfUrl('')
    setFilename('')
  }

  if (checkingExisting) {
    return (
      <div className="flex">
        <Sidebar />
        <main className="flex-1 p-8 bg-bg-base min-h-screen">
          <p className="text-text-secondary">Checking for an existing resume...</p>
        </main>
      </div>
    )
  }

  return (
    <div className="flex">
      <Sidebar />
      <main className="flex-1 p-8 bg-bg-base min-h-screen">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-text-primary mb-1">New Interview</h1>
            <p className="text-text-secondary">
              {hasExisting
                ? 'Review your parsed resume or upload a different one'
                : 'Upload your resume to get started'}
            </p>
          </div>

          {hasExisting && (
            <div className="flex items-center gap-4">
              <button
                onClick={handleUploadNew}
                className="text-text-secondary text-sm hover:text-text-primary transition-colors"
              >
                Upload a different resume
              </button>
              <button
                onClick={handleContinue}
                className="bg-accent text-accent-text font-semibold rounded-lg px-6 py-2.5 hover:opacity-90 transition-opacity"
              >
                Continue to company selection →
              </button>
            </div>
          )}
        </div>

        <div className="flex flex-col gap-6">
          {hasExisting ? (
            <ResumePreview
              resumeData={resumeData}
              extractedText={resumeText}
              pdfUrl={pdfUrl}
              filename={filename}
            />
          ) : (
            <ResumeUploader onUploadComplete={handleUploadComplete} />
          )}
        </div>
      </main>
    </div>
  )
}

export default ResumeUploadPage

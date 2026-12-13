import { useState } from 'react'

function SectionHeader({ icon, title }) {
  return (
    <div className="flex items-center gap-2 text-text-primary font-semibold text-base mb-3">
      <span className="text-text-secondary">{icon}</span>
      <h3>{title}</h3>
    </div>
  )
}

function BulletList({ items, fallbackText }) {
  const bullets = Array.isArray(items) && items.length > 0
    ? items
    : fallbackText
      ? [fallbackText]
      : []

  if (bullets.length === 0) return null

  return (
    <ul className="mt-2 space-y-1.5 list-disc pl-5 text-sm text-text-primary/90 leading-relaxed">
      {bullets.map((item, idx) => (
        <li key={idx}>{item}</li>
      ))}
    </ul>
  )
}

function ResumePreview({ resumeData, extractedText = '', pdfUrl = '', filename = 'resume.pdf' }) {
  const [showRaw, setShowRaw] = useState(false)

  if (!resumeData) return null

  const contact = resumeData.contact || {}
  const contactRows = [
    { label: 'Name', value: contact.name },
    { label: 'Email', value: contact.email },
    { label: 'Phone', value: contact.phone },
    { label: 'LinkedIn', value: contact.linkedin },
    { label: 'GitHub', value: contact.github },
    { label: 'Location', value: contact.location },
  ].filter((row) => Boolean(row.value))

  const skills = resumeData.skills || []
  const skillCategories = resumeData.skill_categories || {}
  const categoryEntries = Object.entries(skillCategories).filter(
    ([, list]) => Array.isArray(list) && list.length > 0
  )

  const experience = resumeData.experience || []
  const education = resumeData.education || []
  const coursework = resumeData.coursework || []
  const projects = resumeData.projects || []
  const achievements = resumeData.achievements || []
  const extracurriculars = resumeData.extracurriculars || []

  const displayName = (filename || 'resume.pdf').replace(/\.pdf$/i, '')

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start w-full">
      {/* Left pane: PDF document viewer */}
      <div className="bg-bg-card border border-border rounded-2xl overflow-hidden flex flex-col">
        <div className="flex items-center justify-between px-4 py-3 border-b border-border bg-bg-card">
          <div className="flex items-center gap-2 min-w-0">
            <svg className="w-4 h-4 text-text-secondary shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
            </svg>
            <span className="text-sm font-medium text-text-primary truncate">{displayName}</span>
          </div>

          {pdfUrl && (
            <div className="flex items-center gap-2 shrink-0">
              <a
                href={pdfUrl}
                target="_blank"
                rel="noreferrer"
                download={filename || 'resume.pdf'}
                title="Download or open PDF"
                className="text-text-secondary hover:text-text-primary p-1.5 rounded-lg hover:bg-bg-card-hover transition-colors"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M7 10l5 5m0 0l5-5m-5 5V3" />
                </svg>
              </a>
            </div>
          )}
        </div>

        {pdfUrl ? (
          <iframe
            src={`${pdfUrl}#toolbar=0&navpanes=0`}
            title={filename || 'Uploaded Resume PDF'}
            className="w-full h-[720px] bg-white"
          />
        ) : (
          <div className="h-[720px] flex flex-col items-center justify-center p-6 text-center text-text-secondary text-sm">
            <p className="mb-2">PDF preview unavailable for this saved session.</p>
            <p className="text-xs">Upload your PDF again to view the live document side-by-side.</p>
          </div>
        )}
      </div>

      {/* Right pane: Full parsed resume details ("What the AI reads") */}
      <div className="bg-bg-card border border-border rounded-2xl overflow-hidden flex flex-col h-[769px]">
        <div className="px-6 py-4 border-b border-border flex items-start justify-between gap-4 shrink-0">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-accent text-sm">✦</span>
              <h2 className="text-text-primary text-base font-semibold">
                What the AI reads during your interviews
              </h2>
            </div>
            <p className="text-text-secondary text-xs mt-0.5">
              Parsed from your PDF. Read-only here.
            </p>
          </div>

          {extractedText && (
            <button
              type="button"
              onClick={() => setShowRaw((prev) => !prev)}
              className="text-xs font-medium text-accent border border-accent/30 bg-accent-soft/40 hover:bg-accent-soft px-2.5 py-1.5 rounded-lg shrink-0 transition-colors"
            >
              {showRaw ? 'Structured view' : 'Raw extracted text'}
            </button>
          )}
        </div>

        <div className="flex-1 overflow-y-auto px-6 py-5 space-y-7">
          {showRaw ? (
            <div>
              <p className="text-text-secondary text-xs mb-3">
                Full Markdown extracted by Docling and chunked for RAG retrieval:
              </p>
              <pre className="whitespace-pre-wrap text-xs text-text-primary/90 font-mono bg-bg-base border border-border rounded-xl p-4 leading-relaxed">
                {extractedText}
              </pre>
            </div>
          ) : (
            <>
              {/* Contact */}
              {contactRows.length > 0 && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M5.121 17.804A13.937 13.937 0 0112 16c2.5 0 4.847.655 6.879 1.804M15 10a3 3 0 11-6 0 3 3 0 016 0z" />
                      </svg>
                    }
                    title="Contact"
                  />
                  <div className="divide-y divide-border/70 border-t border-b border-border/70">
                    {contactRows.map((row) => (
                      <div key={row.label} className="grid grid-cols-3 py-2.5 text-sm gap-4">
                        <span className="text-text-secondary">{row.label}</span>
                        {String(row.value).startsWith('http') ? (
                          <a
                            href={row.value}
                            target="_blank"
                            rel="noreferrer"
                            className="col-span-2 text-accent hover:underline break-all"
                          >
                            {row.value}
                          </a>
                        ) : (
                          <span className="col-span-2 text-text-primary break-words">{row.value}</span>
                        )}
                      </div>
                    ))}
                  </div>
                </section>
              )}

              {/* Experience */}
              {experience.length > 0 && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                      </svg>
                    }
                    title="Experience"
                  />
                  <div className="space-y-5">
                    {experience.map((exp, idx) => {
                      const meta = [exp.organization, exp.duration, exp.location].filter(Boolean).join(' · ')
                      return (
                        <div key={idx}>
                          <p className="text-sm font-semibold text-text-primary">{exp.role}</p>
                          {meta && <p className="text-xs text-text-secondary mt-0.5">{meta}</p>}
                          <BulletList items={exp.bullets} />
                        </div>
                      )
                    })}
                  </div>
                </section>
              )}

              {/* Education */}
              {(education.length > 0 || coursework.length > 0) && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M12 14l9-5-9-5-9 5 9 5z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M12 14l6.16-3.422a12.083 12.083 0 01.665 6.479A11.952 11.952 0 0012 20.055a11.952 11.952 0 00-6.824-2.998 12.078 12.078 0 01.665-6.479L12 14z" />
                      </svg>
                    }
                    title="Education"
                  />
                  <div className="space-y-4">
                    {education.map((edu, idx) => {
                      const meta = [edu.institution, edu.duration, edu.location].filter(Boolean).join(' · ')
                      const details = [
                        edu.cgpa_or_score ? `CGPA / Score: ${edu.cgpa_or_score}` : null,
                        coursework.length > 0 && idx === 0
                          ? `Relevant Coursework: ${coursework.join('; ')}`
                          : null,
                      ]
                        .filter(Boolean)
                        .join('; ')

                      return (
                        <div key={idx}>
                          <p className="text-sm font-semibold text-text-primary">{edu.degree}</p>
                          {meta && <p className="text-xs text-text-secondary mt-0.5">{meta}</p>}
                          {details && (
                            <p className="text-sm text-text-primary/90 mt-1.5 leading-relaxed">{details}</p>
                          )}
                        </div>
                      )
                    })}
                  </div>
                </section>
              )}

              {/* Technical Skills */}
              {(categoryEntries.length > 0 || skills.length > 0) && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      </svg>
                    }
                    title="Technical Skills"
                  />
                  {categoryEntries.length > 0 ? (
                    <div className="space-y-3.5">
                      {categoryEntries.map(([category, items]) => (
                        <div key={category}>
                          <p className="text-xs text-text-secondary mb-1.5">{category}</p>
                          <div className="flex flex-wrap gap-1.5">
                            {items.map((skill) => (
                              <span
                                key={`${category}-${skill}`}
                                className="bg-bg-base border border-border text-text-primary text-xs px-2.5 py-1 rounded-md"
                              >
                                {skill}
                              </span>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="flex flex-wrap gap-1.5">
                      {skills.map((skill) => (
                        <span
                          key={skill}
                          className="bg-bg-base border border-border text-text-primary text-xs px-2.5 py-1 rounded-md"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  )}
                </section>
              )}

              {/* Projects */}
              {projects.length > 0 && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                      </svg>
                    }
                    title="Projects"
                  />
                  <div className="space-y-5">
                    {projects.map((project, idx) => {
                      const githubUrl = project.github_url || (project.link?.includes('github.com') ? project.link : null)
                      const liveUrl = project.live_url || (project.link && !project.link.includes('github.com') && project.link.startsWith('http') ? project.link : null)
                      const fallbackLink = !githubUrl && !liveUrl ? project.link : null
                      const stack = Array.isArray(project.tech_stack) ? project.tech_stack.join(', ') : ''
                      return (
                        <div key={idx}>
                          <p className="text-sm font-semibold text-text-primary">{project.name}</p>
                          {(githubUrl || liveUrl || fallbackLink || project.duration) && (
                            <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-text-secondary mt-0.5">
                              {githubUrl && (
                                <a href={githubUrl} target="_blank" rel="noreferrer" className="text-accent hover:underline">
                                  GitHub
                                </a>
                              )}
                              {githubUrl && liveUrl && <span>·</span>}
                              {liveUrl && (
                                <a href={liveUrl} target="_blank" rel="noreferrer" className="text-accent hover:underline">
                                  Live Site
                                </a>
                              )}
                              {fallbackLink && <span>{fallbackLink}</span>}
                              {(githubUrl || liveUrl || fallbackLink) && project.duration && <span>·</span>}
                              {project.duration && <span>{project.duration}</span>}
                            </div>
                          )}
                          {stack && <p className="text-xs text-accent/90 mt-1">{stack}</p>}
                          <BulletList items={project.bullets} fallbackText={project.description} />
                        </div>
                      )
                    })}
                  </div>
                </section>
              )}

              {/* Achievements & Certifications */}
              {achievements.length > 0 && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                    }
                    title="Achievements & Certifications"
                  />
                  <BulletList items={achievements} />
                </section>
              )}

              {/* Extracurricular Activities */}
              {extracurriculars.length > 0 && (
                <section>
                  <SectionHeader
                    icon={
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.8} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
                      </svg>
                    }
                    title="Extracurricular Activities"
                  />
                  <div className="space-y-4">
                    {extracurriculars.map((item, idx) => {
                      const meta = [item.role, item.duration].filter(Boolean).join(' · ')
                      return (
                        <div key={idx}>
                          <p className="text-sm font-semibold text-text-primary">{item.activity}</p>
                          {meta && <p className="text-xs text-text-secondary mt-0.5">{meta}</p>}
                          <BulletList items={item.bullets} fallbackText={item.description} />
                        </div>
                      )
                    })}
                  </div>
                </section>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export default ResumePreview

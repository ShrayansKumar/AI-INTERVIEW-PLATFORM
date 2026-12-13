RESUME_STRUCTURING_PROMPT = """You are a resume parsing assistant. Extract complete, faithful structured information from the resume text below.

Return ONLY valid JSON (no markdown, no preamble, no explanation) in this exact shape:

{{
  "contact": {{
    "name": "Full Name or null",
    "email": "Email or null",
    "phone": "Phone number or null",
    "linkedin": "LinkedIn handle or URL or null",
    "github": "GitHub handle or URL or null",
    "location": "City/State/Country or null"
  }},
  "skills": ["skill1", "skill2", ...],
  "skill_categories": {{
    "Category Name (e.g. Languages, AI/ML, Frameworks & Libraries, Developer Tools, Databases & Cloud)": ["skill1", "skill2"]
  }},
  "projects": [
    {{
      "name": "Project Name",
      "description": "Brief one-line summary",
      "duration": "approx duration/date if mentioned or null",
      "tech_stack": ["Tech1", "Tech2"],
      "github_url": "GitHub repo URL if present or null",
      "live_url": "Live deployed site URL if present or null",
      "link": "Primary project URL if present or null",
      "bullets": ["Exact bullet point 1", "Exact bullet point 2"]
    }}
  ],
  "experience": [
    {{
      "role": "Role Title",
      "organization": "Org/Project/Lab Name",
      "duration": "approx duration if mentioned or null",
      "location": "Location if mentioned or null",
      "bullets": ["Exact bullet point 1", "Exact bullet point 2"]
    }}
  ],
  "education": [
    {{
      "institution": "Name",
      "degree": "Degree",
      "duration": "approx duration if mentioned or null",
      "location": "Location if mentioned or null",
      "cgpa_or_score": "if mentioned or null"
    }}
  ],
  "coursework": ["course1", "course2", ...],
  "achievements": ["Exact achievement or certification bullet 1", ...],
  "extracurriculars": [
    {{
      "activity": "Activity/Organization Name",
      "role": "Role Title if mentioned or null",
      "duration": "approx duration if mentioned or null",
      "description": "Brief one-line description",
      "bullets": ["Exact bullet point 1", "Exact bullet point 2"]
    }}
  ]
}}

Rules:
- Populate "skills" with ALL flat skill names across all categories (so downstream consumers have the full list).
- Populate "skill_categories" preserving the resume's skill groupings if grouped, or sensible technical categories if flat.
- Preserve every bullet point faithfully in "bullets" with all metrics, tools, and specifics; do not invent information not present in the text.
- Use URLs from "## Extracted Hyperlinks" (and Markdown links) to populate contact.linkedin, contact.github, project.github_url, and project.live_url accurately using their line context.
- If a list section has no data, return [] (or {{}} for skill_categories). Use null for missing optional string fields.

Resume text:
---
{resume_text}
---

JSON output:"""
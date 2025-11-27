import apiClient from './client'

export interface ProjectCreate {
  title: string
  doc_type: 'docx' | 'pptx'
  topic_prompt?: string
  sections: string[]
}

export interface Project {
  id: number
  title: string
  doc_type: string
  topic_prompt?: string
  created_at: string
}

export interface Section {
  id: number
  index: number
  title: string
  generated_text?: string
}

export interface ProjectDetail extends Project {
  sections: Section[]
}

export interface ProjectCreateResponse {
  project_id: number
}

export interface GenerateResponse {
  status: string
}

export interface RefineResponse {
  status: string
  content: string
}

export const projectsApi = {
  create: async (data: ProjectCreate): Promise<ProjectCreateResponse> => {
    const response = await apiClient.post<ProjectCreateResponse>('/projects/', data)
    return response.data
  },

  list: async (): Promise<Project[]> => {
    const response = await apiClient.get<Project[]>('/projects/')
    return response.data
  },

  get: async (id: number): Promise<ProjectDetail> => {
    const response = await apiClient.get<ProjectDetail>(`/projects/${id}`)
    return response.data
  },

  generate: async (id: number): Promise<GenerateResponse> => {
    const response = await apiClient.post<GenerateResponse>(`/projects/${id}/generate`)
    return response.data
  },

  refine: async (sectionId: number, refinementPrompt: string): Promise<RefineResponse> => {
    const response = await apiClient.post<RefineResponse>(
      `/projects/sections/${sectionId}/refine`,
      { section_id: sectionId, refinement_prompt: refinementPrompt }
    )
    return response.data
  },

  export: async (id: number): Promise<void> => {
    const response = await apiClient.get(`/projects/${id}/export`, {
      responseType: 'blob',
    })
    
    // Create blob URL and trigger download
    const blob = new Blob([response.data])
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    
    // Get filename from Content-Disposition header or use default
    const contentDisposition = response.headers['content-disposition']
    let filename = `project_${id}.${response.headers['content-type']?.includes('word') ? 'docx' : 'pptx'}`
    if (contentDisposition) {
      const filenameMatch = contentDisposition.match(/filename="?(.+)"?/i)
      if (filenameMatch) {
        filename = filenameMatch[1]
      }
    }
    
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  },
}


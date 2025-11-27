import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { projectsApi } from '../api/projects'
import { ArrowLeft, Plus, X } from 'lucide-react'
import toast from 'react-hot-toast'

export default function CreateProject() {
  const [title, setTitle] = useState('')
  const [docType, setDocType] = useState<'docx' | 'pptx'>('docx')
  const [topicPrompt, setTopicPrompt] = useState('')
  const [sections, setSections] = useState<string[]>([''])
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const addSection = () => {
    setSections([...sections, ''])
  }

  const removeSection = (index: number) => {
    if (sections.length > 1) {
      setSections(sections.filter((_, i) => i !== index))
    }
  }

  const updateSection = (index: number, value: string) => {
    const newSections = [...sections]
    newSections[index] = value
    setSections(newSections)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!title.trim()) {
      toast.error('Please enter a project title')
      return
    }

    const validSections = sections.filter(s => s.trim())
    if (validSections.length === 0) {
      toast.error('Please add at least one section')
      return
    }

    setLoading(true)
    try {
      const response = await projectsApi.create({
        title: title.trim(),
        doc_type: docType,
        topic_prompt: topicPrompt.trim() || undefined,
        sections: validSections.map(s => s.trim()),
      })
      toast.success('Project created successfully!')
      navigate(`/projects/${response.project_id}`)
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to create project')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="mb-6">
        <button
          onClick={() => navigate('/projects')}
          className="flex items-center space-x-2 text-gray-600 hover:text-gray-900 mb-4"
        >
          <ArrowLeft className="h-4 w-4" />
          <span>Back to Projects</span>
        </button>
        <h1 className="text-3xl font-bold text-gray-900">Create New Project</h1>
        <p className="text-gray-600 mt-2">Set up your document structure</p>
      </div>

      <form onSubmit={handleSubmit} className="card space-y-6">
        <div>
          <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
            Project Title *
          </label>
          <input
            id="title"
            type="text"
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="input"
            placeholder="e.g., Marketing Strategy 2024"
          />
        </div>

        <div>
          <label htmlFor="docType" className="block text-sm font-medium text-gray-700 mb-2">
            Document Type *
          </label>
          <select
            id="docType"
            value={docType}
            onChange={(e) => setDocType(e.target.value as 'docx' | 'pptx')}
            className="input"
          >
            <option value="docx">Word Document (.docx)</option>
            <option value="pptx">PowerPoint Presentation (.pptx)</option>
          </select>
        </div>

        <div>
          <label htmlFor="topicPrompt" className="block text-sm font-medium text-gray-700 mb-2">
            Topic Prompt (Optional)
          </label>
          <textarea
            id="topicPrompt"
            value={topicPrompt}
            onChange={(e) => setTopicPrompt(e.target.value)}
            className="input"
            rows={3}
            placeholder="Describe the main topic or theme for your document..."
          />
        </div>

        <div>
          <div className="flex justify-between items-center mb-2">
            <label className="block text-sm font-medium text-gray-700">
              Sections / Slides *
            </label>
            <button
              type="button"
              onClick={addSection}
              className="flex items-center space-x-1 text-sm text-primary-600 hover:text-primary-700"
            >
              <Plus className="h-4 w-4" />
              <span>Add Section</span>
            </button>
          </div>
          <div className="space-y-3">
            {sections.map((section, index) => (
              <div key={index} className="flex items-center space-x-2">
                <input
                  type="text"
                  value={section}
                  onChange={(e) => updateSection(index, e.target.value)}
                  className="input flex-1"
                  placeholder={`${docType === 'docx' ? 'Section' : 'Slide'} ${index + 1} title`}
                />
                {sections.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeSection(index)}
                    className="p-2 text-red-600 hover:text-red-700"
                  >
                    <X className="h-5 w-5" />
                  </button>
                )}
              </div>
            ))}
          </div>
          <p className="text-sm text-gray-500 mt-2">
            {docType === 'docx'
              ? 'Add section titles for your document'
              : 'Add slide titles for your presentation'}
          </p>
        </div>

        <div className="flex justify-end space-x-4 pt-4">
          <button
            type="button"
            onClick={() => navigate('/projects')}
            className="btn btn-secondary"
          >
            Cancel
          </button>
          <button type="submit" disabled={loading} className="btn btn-primary">
            {loading ? 'Creating...' : 'Create Project'}
          </button>
        </div>
      </form>
    </div>
  )
}


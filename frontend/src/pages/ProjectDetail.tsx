import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { projectsApi, ProjectDetail, Section } from '../api/projects'
import { ArrowLeft, Sparkles, Download, RefreshCw, Edit3 } from 'lucide-react'
import toast from 'react-hot-toast'

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [project, setProject] = useState<ProjectDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [refiningSectionId, setRefiningSectionId] = useState<number | null>(null)
  const [refinementPrompt, setRefinementPrompt] = useState('')
  const [showRefineModal, setShowRefineModal] = useState(false)
  const [selectedSectionId, setSelectedSectionId] = useState<number | null>(null)

  useEffect(() => {
    if (id) {
      loadProject()
    }
  }, [id])

  const loadProject = async () => {
    if (!id) return
    try {
      setLoading(true)
      const data = await projectsApi.get(parseInt(id))
      setProject(data)
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to load project')
      navigate('/projects')
    } finally {
      setLoading(false)
    }
  }

  const handleGenerate = async () => {
    if (!id) return
    setGenerating(true)
    try {
      await projectsApi.generate(parseInt(id))
      toast.success('Content generated successfully!')
      await loadProject()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to generate content')
    } finally {
      setGenerating(false)
    }
  }

  const handleRefine = async (sectionId: number) => {
    if (!refinementPrompt.trim()) {
      toast.error('Please enter a refinement prompt')
      return
    }

    setRefiningSectionId(sectionId)
    try {
      await projectsApi.refine(sectionId, refinementPrompt)
      toast.success('Content refined successfully!')
      await loadProject()
      setShowRefineModal(false)
      setRefinementPrompt('')
      setSelectedSectionId(null)
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to refine content')
    } finally {
      setRefiningSectionId(null)
    }
  }

  const handleExport = async () => {
    if (!id) return
    try {
      await projectsApi.export(parseInt(id))
      toast.success('Document exported successfully!')
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to export document')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (!project) {
    return null
  }

  const hasGeneratedContent = project.sections.some(s => s.generated_text)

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
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{project.title}</h1>
            {project.topic_prompt && (
              <p className="text-gray-600 mt-2">{project.topic_prompt}</p>
            )}
            <div className="flex items-center space-x-4 mt-4">
              <span className="text-sm text-gray-500">
                Type: <span className="font-medium uppercase">{project.doc_type}</span>
              </span>
              <span className="text-sm text-gray-500">
                Sections: <span className="font-medium">{project.sections.length}</span>
              </span>
            </div>
          </div>
          <div className="flex space-x-3">
            {!hasGeneratedContent && (
              <button
                onClick={handleGenerate}
                disabled={generating}
                className="btn btn-primary flex items-center space-x-2"
              >
                <Sparkles className="h-5 w-5" />
                <span>{generating ? 'Generating...' : 'Generate Content'}</span>
              </button>
            )}
            {hasGeneratedContent && (
              <>
                <button
                  onClick={handleExport}
                  className="btn btn-secondary flex items-center space-x-2"
                >
                  <Download className="h-5 w-5" />
                  <span>Export</span>
                </button>
                <button
                  onClick={handleGenerate}
                  disabled={generating}
                  className="btn btn-secondary flex items-center space-x-2"
                >
                  <RefreshCw className={`h-5 w-5 ${generating ? 'animate-spin' : ''}`} />
                  <span>Regenerate</span>
                </button>
              </>
            )}
          </div>
        </div>
      </div>

      <div className="space-y-6">
        {project.sections.map((section, index) => (
          <SectionCard
            key={section.id}
            section={section}
            index={index}
            onRefine={(sectionId) => {
              setSelectedSectionId(sectionId)
              setShowRefineModal(true)
            }}
          />
        ))}
      </div>

      {/* Refinement Modal */}
      {showRefineModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">Refine Content</h2>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Refinement Instructions
              </label>
              <textarea
                value={refinementPrompt}
                onChange={(e) => setRefinementPrompt(e.target.value)}
                className="input"
                rows={4}
                placeholder="e.g., Make it more concise, add more technical details, change the tone to be more casual..."
              />
            </div>
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => {
                  setShowRefineModal(false)
                  setRefinementPrompt('')
                  setSelectedSectionId(null)
                }}
                className="btn btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  if (selectedSectionId) {
                    handleRefine(selectedSectionId)
                  }
                }}
                disabled={refiningSectionId !== null || !selectedSectionId}
                className="btn btn-primary"
              >
                {refiningSectionId === selectedSectionId ? 'Refining...' : 'Apply Refinement'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

interface SectionCardProps {
  section: Section
  index: number
  onRefine: (sectionId: number) => void
}

function SectionCard({ section, index, onRefine }: SectionCardProps) {
  return (
    <div className="card">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-xl font-semibold text-gray-900">
            {index + 1}. {section.title}
          </h3>
        </div>
        {section.generated_text && (
          <button
            onClick={() => onRefine(section.id)}
            className="flex items-center space-x-2 text-sm text-primary-600 hover:text-primary-700"
          >
            <Edit3 className="h-4 w-4" />
            <span>Refine</span>
          </button>
        )}
      </div>
      {section.generated_text ? (
        <div className="prose max-w-none">
          <div className="bg-gray-50 rounded-lg p-4 whitespace-pre-wrap text-gray-800">
            {section.generated_text}
          </div>
        </div>
      ) : (
        <div className="text-center py-8 text-gray-500">
          <p>No content generated yet. Click "Generate Content" to create AI-generated content.</p>
        </div>
      )}
    </div>
  )
}


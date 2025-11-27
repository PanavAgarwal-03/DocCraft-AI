# OceanAI Author

An AI-powered document authoring platform that allows users to create, generate, and refine documents with AI assistance.

## Features

- 🔐 **User Authentication** - Secure JWT-based authentication
- 📝 **Project Management** - Create and manage Word (.docx) and PowerPoint (.pptx) projects
- 🤖 **AI Content Generation** - Generate professional content for document sections
- ✏️ **Content Refinement** - Refine generated content with custom prompts
- 📄 **Document Export** - Export completed documents in native formats

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database management
- **JWT** - Authentication
- **python-docx / python-pptx** - Document generation

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling

## Project Structure

```
.
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── api/      # API endpoints
│   │   ├── core/     # Configuration and security
│   │   └── ...
│   └── requirements.txt
└── frontend/         # React frontend
    ├── src/
    └── package.json
```

## Getting Started

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Usage

1. **Register/Login** - Create an account or sign in
2. **Create Project** - Create a new Word or PowerPoint project with sections
3. **Generate Content** - Use AI to generate content for all sections
4. **Refine Content** - Refine individual sections with custom prompts
5. **Export** - Download your completed document

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user

### Projects
- `POST /api/projects/` - Create project
- `GET /api/projects/` - List projects
- `GET /api/projects/{id}` - Get project details
- `POST /api/projects/{id}/generate` - Generate AI content
- `POST /api/projects/sections/{id}/refine` - Refine section
- `GET /api/projects/{id}/export` - Export document

## Development

### Backend
- Database: SQLite (default) or PostgreSQL
- Auto-creates database tables on startup
- JWT tokens expire after 24 hours (configurable)

### Frontend
- Hot module replacement enabled
- TypeScript strict mode
- ESLint configured

## License

MIT


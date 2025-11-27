# OceanAI Author - Frontend

Modern React + TypeScript frontend for the OceanAI Author application.

## Features

- 🔐 User authentication (Login/Register)
- 📝 Project management (Create, List, View)
- 🤖 AI-powered content generation
- ✏️ Content refinement
- 📄 Document export (.docx, .pptx)

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Router** - Routing
- **Axios** - HTTP client
- **React Hot Toast** - Notifications

## Getting Started

### Prerequisites

- Node.js 18+ and npm/yarn

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Build

```bash
npm run build
```

### Environment Variables

Create a `.env` file (optional):

```env
VITE_API_URL=http://localhost:8000/api
```

## Project Structure

```
frontend/
├── src/
│   ├── api/          # API client and endpoints
│   ├── components/   # Reusable components
│   ├── contexts/     # React contexts (Auth)
│   ├── pages/        # Page components
│   ├── App.tsx       # Main app component
│   └── main.tsx      # Entry point
├── public/           # Static assets
└── package.json      # Dependencies
```

## API Integration

The frontend communicates with the backend API at `http://localhost:8000/api`. Make sure the backend is running before starting the frontend.

## Features Overview

### Authentication
- User registration
- User login
- JWT token management
- Protected routes

### Projects
- Create new projects (Word or PowerPoint)
- List all user projects
- View project details with sections
- Generate AI content for all sections
- Refine individual section content
- Export documents

## License

MIT


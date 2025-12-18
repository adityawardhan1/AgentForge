# AgentForge - Enterprise AI Agent Platform

> A production-ready Django + React platform for building, deploying, and managing AI-powered customer support agents.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-5.0-green)
![React](https://img.shields.io/badge/React-18-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Overview

AgentForge enables enterprises to rapidly deploy intelligent conversational AI agents with minimal setup. Built with scalability and performance in mind, it provides a complete solution for managing multiple AI agents, tracking analytics, and delivering seamless customer experiences.

**Why I Built This:** To deeply understand the AI agent platform space and explore the technical challenges in building enterprise-grade conversational AI systems, inspired by companies like Giga that are revolutionizing customer support.

## ✨ Key Features

### Core Functionality
- 🤖 **Multi-Agent Management** - Create and manage multiple AI agents with unique personalities
- 💬 **Real-Time Conversations** - Powered by GPT-4 with response time tracking
- 📊 **Analytics Dashboard** - Track conversations, response times, and user ratings
- 📄 **Knowledge Base Integration** - Upload PDFs to give agents domain-specific knowledge
- 🎯 **Conversation Context** - Maintains context across multi-turn conversations

### Technical Highlights
- ⚡ **Optimized API Integration** - Efficient OpenAI API usage with context management
- 🔄 **Session Management** - Persistent conversation sessions with full history
- 📈 **Performance Metrics** - Real-time tracking of response times and resolution rates
- 🎨 **Modern UI** - Responsive interface with dark mode support
- 🐳 **Containerized** - Docker-ready for easy deployment

## 🛠️ Tech Stack

### Backend
- **Django 5.0** - Python web framework
- **Django REST Framework** - RESTful API
- **OpenAI API (GPT-4)** - Conversational AI
- **PyPDF2** - PDF text extraction
- **SQLite/PostgreSQL** - Database

### Frontend
- **React 18** - UI library
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Chart.js** - Data visualization
- **React Router** - Routing

### DevOps
- **Docker** - Containerization
- **Render.com** - Backend hosting
- **Vercel** - Frontend hosting

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   React     │─────▶│   Django     │─────▶│   OpenAI    │
│   Frontend  │      │   REST API   │      │   GPT-4     │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │   SQLite/    │
                     │  PostgreSQL  │
                     └──────────────┘
```

## 📁 Project Structure

```
agentforge/
├── backend/
│   ├── config/             # Django settings
│   ├── agents/             # Agent management
│   ├── conversations/      # Chat & AI service
│   ├── analytics/          # Analytics endpoints
│   ├── knowledge/          # PDF knowledge base
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   └── services/       # API client
│   ├── package.json
│   └── vite.config.js
├── docker/
│   ├── Dockerfile.backend
│   └── docker-compose.yml
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- OpenAI API key

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Start server
python manage.py runserver
```

Backend runs at: http://localhost:8000

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Start development server
npm run dev
```

Frontend runs at: http://localhost:5173

## 🔧 Configuration

### Environment Variables

**Backend (.env):**
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
OPENAI_API_KEY=sk-proj-your-openai-key
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

**Frontend (.env):**
```env
VITE_API_URL=http://localhost:8000/api
```

## 📡 API Endpoints

### Agents
- `GET /api/agents/` - List all agents
- `POST /api/agents/` - Create agent
- `GET /api/agents/{id}/` - Get agent details
- `GET /api/agents/{id}/stats/` - Get agent statistics

### Chat
- `POST /api/conversations/chat/` - Send message and get AI response

### Conversations
- `GET /api/conversations/` - List conversations
- `GET /api/conversations/{id}/` - Get conversation with messages
- `POST /api/conversations/{id}/end/` - End conversation
- `POST /api/conversations/{id}/rate/` - Rate conversation

### Analytics
- `GET /api/analytics/dashboard/` - Dashboard metrics

### Knowledge Base
- `GET /api/knowledge/` - List knowledge bases
- `POST /api/knowledge/` - Upload PDF

## 🐳 Docker Deployment

```bash
cd docker

# Set environment variables
export OPENAI_API_KEY=your-key
export SECRET_KEY=your-secret

# Build and run
docker-compose up --build
```

## ☁️ Cloud Deployment

### Backend (Render.com)
1. Connect GitHub repo to Render
2. Use `render.yaml` configuration
3. Set `OPENAI_API_KEY` environment variable

### Frontend (Vercel)
1. Import `frontend/` folder to Vercel
2. Set `VITE_API_URL` to your Render backend URL

## 🧪 Testing

### Backend
```bash
cd backend
python manage.py test
```

### Frontend
```bash
cd frontend
npm run build  # Verify build succeeds
```

## 📝 Usage Guide

1. **Create an Agent**
   - Click "Create Agent"
   - Fill in name, description, and system prompt
   - Adjust temperature (creativity) and max tokens (response length)

2. **Start a Conversation**
   - Click "Start Chat" on any agent card
   - Type your message and press Enter
   - View AI response with response time

3. **View Analytics**
   - Navigate to Analytics dashboard
   - See total conversations, response times, ratings

4. **Upload Knowledge Base**
   - Upload PDFs to give agents domain-specific knowledge
   - Agent will use this context in conversations

## 🎯 Design Decisions

- **Django over Flask**: Built-in ORM, admin panel, batteries-included approach
- **Monolithic REST API**: Simpler deployment for MVP stage
- **Client-side state**: React manages conversation state for responsive UI
- **PDF text extraction**: Server-side processing reduces frontend complexity

## 📄 License

MIT License - see LICENSE file for details

## 👤 Author

Built by Aditya Wardhan

---

**Note:** This project was built to demonstrate enterprise-level thinking for AI agent platforms. Feedback and contributions welcome!

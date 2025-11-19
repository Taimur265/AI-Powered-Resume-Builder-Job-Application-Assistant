# AI-Powered Resume Builder & Job Application Assistant

A comprehensive platform that helps job seekers create optimized resumes, tailor applications to specific jobs, generate cover letters, and prepare for interviews—all powered by AI.

## Features

### 1. Smart Resume Builder
- Create ATS-optimized, professionally formatted resumes
- AI-powered content enhancement and keyword optimization
- Transform weak bullet points into quantified achievements
- Multiple professional templates

### 2. Job Description Analyzer & Resume Tailor
- Analyze job postings and extract key requirements
- Automatically tailor your resume to match job descriptions
- Keyword gap analysis with match scores
- Version management for different applications

### 3. AI Cover Letter Generator
- Generate personalized cover letters
- Multiple tone options (professional, confident, enthusiastic)
- Company research integration
- Alternative opening suggestions

### 4. Interview Preparation Assistant
- AI-generated likely interview questions
- Suggested answers using STAR format
- Practice mode with feedback
- Company-specific preparation

### 5. Application Tracker & Analytics
- Track all job applications in one place
- Monitor application status and progress
- Analytics on response rates and performance
- Follow-up reminders

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Database ORM
- **OpenAI/Anthropic** - AI integration
- **JWT** - Authentication

### Frontend
- **React** - UI library
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Query** - Data fetching
- **Zustand** - State management

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── models/          # SQLAlchemy models
│   │   ├── routes/          # API endpoints
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic & AI services
│   │   ├── config.py        # Settings
│   │   └── database.py      # Database connection
│   ├── main.py              # FastAPI application
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── stores/          # Zustand stores
│   │   ├── lib/             # Utilities & API client
│   │   └── App.tsx          # Main app component
│   └── package.json         # Node dependencies
└── docker-compose.yml       # Docker configuration
```

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- OpenAI or Anthropic API key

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

4. Create `.env` file:
```bash
cp ../.env.example .env
```

5. Configure your API keys in `.env`:
```env
OPENAI_API_KEY=your_key_here
# or
ANTHROPIC_API_KEY=your_key_here
AI_PROVIDER=openai  # or anthropic
```

6. Run the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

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

### Using Docker

1. Create `.env` file in project root:
```bash
cp .env.example .env
```

2. Configure your API keys

3. Run with Docker Compose:
```bash
docker-compose up --build
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Main Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/register` | POST | Register new user |
| `/auth/login` | POST | Login and get token |
| `/resume/create` | POST | Create new resume |
| `/resume/optimize` | POST | Optimize resume with AI |
| `/resume/tailor` | POST | Tailor resume to job |
| `/cover-letter/generate` | POST | Generate cover letter |
| `/interview/prepare` | POST | Generate interview prep |
| `/job/analyze` | POST | Analyze job description |
| `/job/applications` | GET | List applications |
| `/job/analytics` | GET | Get application analytics |

## AI Integration

The application supports two AI providers:

### OpenAI
Set in `.env`:
```env
OPENAI_API_KEY=sk-...
AI_PROVIDER=openai
```

### Anthropic Claude
Set in `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-...
AI_PROVIDER=anthropic
```

### Demo Mode
If no API keys are provided, the app runs in demo mode with mock responses.

## Pakistan-Specific Features

- PKR salary formatting
- Local date format (DD/MM/YYYY)
- Support for local certifications (ACCA, ICAP, ICMA)
- Pakistan-specific industries

## Pricing Tiers

### Free Tier
- 1 resume
- 3 job tailoring/month
- 3 cover letters/month
- Basic interview prep

### Pro Tier ($9/month)
- Unlimited resumes
- Unlimited tailoring
- Unlimited cover letters
- Full interview prep with practice mode
- Application tracker
- LinkedIn optimizer

### Lifetime Deal ($49)
- All Pro features forever

## Development

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```

### Code Formatting
```bash
# Backend
black .

# Frontend
npm run lint
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For support, please open an issue on GitHub or contact taimurzia265@gmail.com.

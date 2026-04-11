# Frontend — Web (Next.js + React)

Website for desktop and tablets using Next.js 14.

## Setup

```bash
cd frontend/web
npm install
cp .env.local.example .env.local
npm run dev
```

Website runs on `http://localhost:3000`

## Tech Stack
- **Framework**: Next.js 14
- **UI Framework**: React 18
- **Styling**: TailwindCSS
- **State**: Zustand/Redux
- **API Client**: Axios
- **Database**: Supabase (via backend)

## Project Structure

```
web/
├── app/               # Next.js App Router pages
├── components/        # Reusable React components
├── lib/              # Utilities (API wrapper, constants)
├── store/            # State management
├── styles/           # TailwindCSS + global styles
├── public/           # Static assets
├── next.config.js
├── tailwind.config.ts
└── package.json
```

## Available Pages

- `/` — Home feed with highlights, posts, trending events
- `/events` — Event discovery
- `/colleges` — College directory
- `/profile` — User profile
- `/chat` — Messaging
- `/notifications` — Notifications
- `/admin` — Admin panel

## API Integration

All API calls go through `lib/api.ts`:

```typescript
import { api } from '@/lib/api';

// Automatically adds auth token from Supabase
const posts = await api.get('/feed/posts');
const event = await api.post('/events', { title: 'New Event' });
```

## Running with Docker

```bash
docker build -f infra/Dockerfile.web .
docker run -p 3000:3000
```

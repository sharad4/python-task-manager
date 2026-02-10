# Enterprise Task Manager - Frontend

React 19 + Vite application with modern best practices.

## 🚀 Features

- **React 19**: Latest React with improved performance
- **Vite**: Lightning-fast HMR and build times
- **Tailwind CSS**: Utility-first styling
- **Zustand**: Minimal, fast state management
- **React Router v6**: Modern client-side routing
- **Axios**: Promise-based HTTP client
- **React Hot Toast**: Beautiful notifications

## 📦 Installation

```bash
npm install
```

## 🏃 Development

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## 🏗️ Build

```bash
npm run build    # Production build
npm run preview  # Preview production build
```

## 📁 Project Structure

```
src/
├── components/
│   ├── common/           # Reusable components
│   │   ├── Layout.jsx    # Main layout with navigation
│   │   └── ProtectedRoute.jsx  # Auth guard
│   └── features/         # Feature-specific components
│       ├── auth/         # Authentication pages
│       ├── dashboard/    # Dashboard view
│       └── tasks/        # Task management
├── hooks/                # Custom React hooks
├── services/             # API services
│   └── api.js           # Axios configuration
├── store/                # State management
│   └── authStore.js     # Authentication store
├── styles/
│   └── index.css        # Global styles
├── App.jsx              # Main app component
└── main.jsx             # Entry point
```

## 🎨 Styling

Uses Tailwind CSS with custom utility classes defined in `styles/index.css`:

- `.btn-primary` - Primary button style
- `.btn-secondary` - Secondary button style
- `.input-field` - Form input style
- `.card` - Card container style

## 🔐 Authentication

- JWT tokens stored in localStorage
- Automatic token refresh on API errors
- Protected routes redirect to login
- User info cached in Zustand store

## 📡 API Integration

All API calls go through `services/api.js`:
- Automatic token injection
- Error interceptors
- Response transformation

## 🧩 State Management

Zustand store (`store/authStore.js`):
- User authentication state
- Login/logout actions
- User profile data

## 🎯 Key Components

### Layout
Main navigation and page structure for authenticated users.

### ProtectedRoute
Guards routes requiring authentication. Redirects to login if not authenticated.

### Login/Register
Authentication forms with validation and error handling.

### Dashboard
Overview with task statistics and recent tasks.

### TaskList
Full CRUD operations for tasks with modal forms.

## 🚀 Deployment

### Netlify/Vercel
```bash
npm run build
# Deploy dist/ folder
```

### Docker
```bash
docker build -t task-manager-frontend .
docker run -p 80:80 task-manager-frontend
```

## 🔧 Environment Variables

Create `.env` file:
```env
VITE_API_URL=http://localhost:8000
```

## 📚 Learn More

- [React 19 Docs](https://react.dev)
- [Vite Docs](https://vitejs.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [Zustand](https://github.com/pmndrs/zustand)

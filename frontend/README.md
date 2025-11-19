# BeatSuite Frontend

Pediatric Ambient Control System - React Frontend Application

## Overview

This is the React frontend for the BeatSuite system, providing an intuitive interface for controlling therapeutic lighting and music in pediatric patient rooms using AI-driven multi-agent orchestration.

## Features

- **State Controller**: Interactive controls for patient age, heart rate, movement, and medical context
- **Lamp Visualizer**: Beautiful 3D lamp with animated color and brightness transitions
- **Music Player**: Full-featured player with YouTube embed and playlist management
- **Preset Scenarios**: Quick selection of common patient situations
- **Activity Log**: Complete history of orchestrations with export functionality
- **Real-time Validation**: Enforces HR-movement correlation rules
- **Error Handling**: Comprehensive error boundaries and user-friendly messages

## Tech Stack

- **React 18**: Modern functional components with hooks
- **Tailwind CSS**: Utility-first styling
- **PropTypes**: Runtime type checking
- **Fetch API**: Backend communication
- **Create React App**: Build tooling

## Prerequisites

- Node.js >= 16.0.0
- npm >= 8.0.0
- Backend API running (default: http://localhost:8000)

## Installation

```bash
# Install dependencies
npm install

# Copy environment template
cp .env.example .env

# Edit .env with your backend URL
# REACT_APP_API_URL=http://localhost:8000
```

## Development

```bash
# Start development server (http://localhost:3000)
npm start

# Run tests
npm test

# Build for production
npm build

# Format code
npm run format

# Lint code
npm run lint
```

## Environment Variables

All environment variables must be prefixed with `REACT_APP_`:

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_API_TIMEOUT=30000
REACT_APP_DEV_MODE=true
REACT_APP_ENABLE_EXPORT=true
REACT_APP_ENABLE_PRESETS=true
REACT_APP_LAMP_TRANSITION_DURATION=2
REACT_APP_HEALTH_CHECK_INTERVAL=30000
REACT_APP_MAX_LOG_ENTRIES=100
```

## Project Structure

```
frontend/
├── public/
│   └── index.html              # HTML template
├── src/
│   ├── components/
│   │   ├── StateController.jsx     # Patient state input controls
│   │   ├── LampVisualizer.jsx      # Animated lamp visualization
│   │   ├── MusicPlayer.jsx         # Music player with YouTube
│   │   ├── PresetButtons.jsx       # Quick scenario selection
│   │   ├── ActivityLog.jsx         # Orchestration history
│   │   ├── LoadingSpinner.jsx      # Loading indicator
│   │   └── ErrorBoundary.jsx       # Error boundary component
│   ├── services/
│   │   └── api.js                  # API client with interceptors
│   ├── utils/
│   │   └── colorUtils.js           # Color manipulation utilities
│   ├── App.jsx                     # Main application component
│   ├── App.css                     # Global styles
│   ├── index.js                    # Entry point
│   └── index.css                   # Tailwind imports
├── package.json
├── tailwind.config.js
├── postcss.config.js
└── .env.example
```

## Component Documentation

### StateController
Interactive controls for patient state with real-time validation.

**Props:**
- `onStateChange` (function): Callback with validated state object
- `disabled` (boolean): Disable all controls
- `initialState` (object): Initial patient state

### LampVisualizer
Animated 3D lamp with therapeutic lighting effects.

**Props:**
- `color` (string): Hex color code
- `lux` (number): Illuminance (0-1000)
- `reasoning` (string): AI explanation text
- `transitionSeconds` (number): Transition duration

### MusicPlayer
Full music player with YouTube embed and playlist.

**Props:**
- `tracks` (array): Array of music track objects
- `volume` (number): Recommended volume (0-100)
- `reasoning` (string): AI therapeutic analysis
- `primaryTrack` (object): Main recommended track

### PresetButtons
Quick selection buttons for common scenarios.

**Props:**
- `onPresetSelect` (function): Callback with selected preset
- `disabled` (boolean): Disable buttons
- `selectedPreset` (object): Currently selected preset

### ActivityLog
Activity history with filtering and export.

**Props:**
- `activities` (array): Array of activity log entries
- `onClear` (function): Callback to clear log
- `onExport` (function): Callback to export data

## API Integration

The frontend communicates with the backend API using these endpoints:

- `POST /orchestrate` - Main orchestration request
- `GET /presets` - Fetch preset scenarios
- `GET /health` - Health check
- `GET /status` - System status

All API calls include:
- Request/response interceptors
- Correlation IDs for tracing
- Automatic retry logic
- Error handling with user-friendly messages
- Development mode logging

## Design System

**Colors:**
- Primary: Blue (#3B82F6)
- Success: Green (#10B981)
- Warning: Orange (#F59E0B)
- Error: Red (#EF4444)

**Typography:**
- Headings: Bold, sans-serif
- Body: Medium, sans-serif
- Code: Monospace

**Spacing:**
- Component padding: 1.5rem (p-6)
- Section gaps: 1rem (gap-4)
- Border radius: 0.75rem (rounded-xl)

**Animations:**
- UI transitions: 200-300ms
- Therapeutic transitions: 2-3s
- Easing: ease-in-out

## Testing

```bash
# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test file
npm test -- StateController.test.jsx
```

## Building for Production

```bash
# Create optimized production build
npm run build

# The build output will be in the build/ directory
# Deploy the contents to your hosting platform
```

## Deployment

### Firebase Hosting

```bash
# Install Firebase CLI
npm install -g firebase-tools

# Initialize Firebase
firebase init hosting

# Build and deploy
npm run build
firebase deploy --only hosting
```

### Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel
```

### Netlify

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Build
npm run build

# Deploy
netlify deploy --prod --dir=build
```

## Troubleshooting

### Backend Connection Issues
- Verify `REACT_APP_API_URL` in `.env`
- Check backend is running
- Check CORS configuration in backend

### Build Errors
- Clear node_modules: `rm -rf node_modules && npm install`
- Clear cache: `npm cache clean --force`
- Check Node version: `node --version` (should be >= 16)

### Styling Issues
- Verify Tailwind is configured in `tailwind.config.js`
- Check PostCSS is configured in `postcss.config.js`
- Ensure `index.css` imports Tailwind directives

## Contributing

1. Follow React best practices
2. Use functional components with hooks
3. Add PropTypes to all components
4. Write comprehensive comments
5. Test all components
6. Follow the existing code style

## License

MIT License - See LICENSE file for details

## Support

For issues or questions, please contact the development team.

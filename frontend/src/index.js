/**
 * BeatSuite - Main Entry Point
 * Pediatric Ambient Control System
 */

import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

// Get root element
const rootElement = document.getElementById('root');

// Ensure root element exists
if (!rootElement) {
  throw new Error('Root element not found. Make sure index.html has a div with id="root"');
}

// Create React root
const root = ReactDOM.createRoot(rootElement);

// Render app
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

// Log app initialization
if (process.env.NODE_ENV === 'development') {
  console.log('%c🏥 BeatSuite Initialized', 'color: #3B82F6; font-size: 16px; font-weight: bold;');
  console.log('%cPediatric Ambient Control System', 'color: #6B7280; font-size: 14px;');
  console.log(`%cAPI URL: ${process.env.REACT_APP_API_URL || 'http://localhost:8000'}`, 'color: #10B981; font-size: 12px;');
  console.log('%cDevelopment Mode Active', 'color: #F59E0B; font-size: 12px;');
}

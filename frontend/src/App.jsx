import React, { useState, useEffect } from 'react';
import ErrorBoundary from './components/ErrorBoundary';
import StateController from './components/StateController';
import LampVisualizer from './components/LampVisualizer';
import MusicPlayer from './components/MusicPlayer';
import PresetButtons from './components/PresetButtons';
import ActivityLog from './components/ActivityLog';
import LoadingSpinner from './components/LoadingSpinner';
import {
  orchestrateEnvironment,
  getPresets,
  checkAPIAvailability,
  getAPIBaseURL
} from './services/api';
import './App.css';

/**
 * Main Application Component
 * Pediatric Ambient Control System
 *
 * Integrates all UI components with backend API
 * Manages global state and orchestration flow
 */
function App() {
  // State management
  const [isLoading, setIsLoading] = useState(false);
  const [orchestrationResponse, setOrchestrationResponse] = useState(null);
  const [activities, setActivities] = useState([]);
  const [apiStatus, setApiStatus] = useState({ available: true, error: null });
  const [presets, setPresets] = useState([]);
  const [selectedPreset, setSelectedPreset] = useState(null);
  const [currentPatientState, setCurrentPatientState] = useState(null);

  /**
   * Check API availability on mount
   */
  useEffect(() => {
    const checkAPI = async () => {
      const status = await checkAPIAvailability();
      setApiStatus(status);

      if (!status.available) {
        console.error('Backend API unavailable:', status.error);
      }
    };

    checkAPI();

    // Check every 30 seconds
    const interval = setInterval(checkAPI, 30000);
    return () => clearInterval(interval);
  }, []);

  /**
   * Load presets on mount
   */
  useEffect(() => {
    const loadPresets = async () => {
      try {
        const presetData = await getPresets();
        setPresets(presetData);
      } catch (error) {
        console.error('Failed to load presets:', error);
        // Presets are optional, don't block app
      }
    };

    if (apiStatus.available) {
      loadPresets();
    }
  }, [apiStatus.available]);

  /**
   * Handle orchestration request
   * @param {Object} state - Patient state object
   */
  const handleOrchestrate = async (state) => {
    // Validate state before sending
    if (!state.isValid) {
      console.warn('Invalid state, skipping orchestration:', state);
      return;
    }

    setIsLoading(true);
    setCurrentPatientState(state);

    try {
      // Call orchestration API
      const response = await orchestrateEnvironment({
        age_group: state.age_group,
        heart_rate: state.heart_rate,
        movement: state.movement,
        medical_context: state.medical_context
      });

      // Update current orchestration
      setOrchestrationResponse(response);

      // Add to activity log
      const activity = {
        timestamp: new Date().toISOString(),
        patient_state: {
          age_group: state.age_group,
          heart_rate: state.heart_rate,
          movement: state.movement,
          medical_context: state.medical_context
        },
        safety: response.safety,
        light: response.light,
        music: response.music,
        summary: response.summary
      };

      setActivities(prev => [activity, ...prev]); // Newest first

      console.log('Orchestration successful:', response);
    } catch (error) {
      console.error('Orchestration failed:', error);

      // Add error to activity log
      const errorActivity = {
        timestamp: new Date().toISOString(),
        patient_state: {
          age_group: state.age_group,
          heart_rate: state.heart_rate,
          movement: state.movement,
          medical_context: state.medical_context
        },
        safety: {
          is_valid: false,
          message: error.message || 'Orchestration failed'
        },
        light: null,
        music: null,
        summary: null
      };

      setActivities(prev => [errorActivity, ...prev]);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle preset selection
   * @param {Object} preset - Preset scenario object
   */
  const handlePresetSelect = (preset) => {
    setSelectedPreset(preset);

    // Orchestrate with preset's patient state
    const stateWithValidation = {
      ...preset.patient_state,
      isValid: true // Presets are pre-validated
    };

    handleOrchestrate(stateWithValidation);
  };

  /**
   * Clear activity log
   */
  const handleClearLog = () => {
    setActivities([]);
    console.log('Activity log cleared');
  };

  /**
   * Export activity log
   */
  const handleExportLog = () => {
    try {
      const dataStr = JSON.stringify(activities, null, 2);
      const blob = new Blob([dataStr], { type: 'application/json' });
      const url = URL.createObjectURL(blob);

      const link = document.createElement('a');
      link.href = url;
      link.download = `beatsuite-activity-log-${Date.now()}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);

      URL.revokeObjectURL(url);
      console.log('Activity log exported');
    } catch (error) {
      console.error('Export failed:', error);
    }
  };

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
        {/* Header */}
        <header className="bg-white shadow-md border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="text-4xl font-bold text-gray-800 flex items-center">
                  <span className="mr-3">🏥</span>
                  BeatSuite
                  <span className="ml-3 text-lg font-normal text-gray-500">
                    Pediatric Ambient Control System
                  </span>
                </h1>
                <p className="text-sm text-gray-600 mt-2">
                  AI-driven light and music orchestration for children's hospital rooms
                </p>
              </div>

              {/* API Status Indicator */}
              <div className="flex items-center gap-2">
                <div className={`w-3 h-3 rounded-full ${apiStatus.available ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
                <span className="text-sm text-gray-600">
                  {apiStatus.available ? 'Backend Connected' : 'Backend Offline'}
                </span>
                <span className="text-xs text-gray-400 ml-2">
                  {getAPIBaseURL()}
                </span>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-6 py-8 space-y-8">
          {/* API Error Banner */}
          {!apiStatus.available && (
            <div className="bg-red-50 border-l-4 border-red-500 p-6 rounded-lg shadow-md">
              <div className="flex items-center">
                <svg className="w-6 h-6 text-red-600 mr-3" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                </svg>
                <div>
                  <h3 className="text-lg font-semibold text-red-800">Backend API Unavailable</h3>
                  <p className="text-sm text-red-700 mt-1">
                    {apiStatus.error || 'Cannot connect to backend. Please ensure the server is running.'}
                  </p>
                  <p className="text-xs text-red-600 mt-2">
                    Expected URL: {getAPIBaseURL()}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Preset Scenarios */}
          <section>
            <PresetButtons
              onPresetSelect={handlePresetSelect}
              disabled={!apiStatus.available || isLoading}
              selectedPreset={selectedPreset}
            />
          </section>

          {/* State Controller */}
          <section>
            <StateController
              onStateChange={handleOrchestrate}
              disabled={!apiStatus.available || isLoading}
              initialState={currentPatientState}
            />
          </section>

          {/* Loading State */}
          {isLoading && (
            <section className="flex justify-center py-8">
              <LoadingSpinner
                message="Orchestrating therapeutic environment..."
                size="lg"
              />
            </section>
          )}

          {/* Orchestration Results */}
          {orchestrationResponse && !isLoading && (
            <section className="space-y-6">
              {/* Safety Warning (if invalid) */}
              {orchestrationResponse.safety?.is_valid === false && (
                <div className="bg-yellow-50 border-l-4 border-yellow-500 p-6 rounded-lg shadow-md">
                  <div className="flex items-center">
                    <svg className="w-6 h-6 text-yellow-600 mr-3" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                    </svg>
                    <div>
                      <h3 className="text-lg font-semibold text-yellow-800">Safety Warning</h3>
                      <p className="text-sm text-yellow-700 mt-1">
                        {orchestrationResponse.safety.message}
                      </p>
                    </div>
                  </div>
                </div>
              )}

              {/* Light & Music Visualization */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Lamp Visualizer */}
                {orchestrationResponse.light && (
                  <LampVisualizer
                    color={orchestrationResponse.light.color}
                    lux={orchestrationResponse.light.lux}
                    reasoning={orchestrationResponse.light.reasoning}
                    transitionSeconds={2}
                  />
                )}

                {/* Music Player */}
                {orchestrationResponse.music && (
                  <MusicPlayer
                    tracks={orchestrationResponse.music.tracks || []}
                    volume={orchestrationResponse.music.volume}
                    reasoning={orchestrationResponse.music.reasoning}
                    primaryTrack={orchestrationResponse.music.primary_track}
                  />
                )}
              </div>

              {/* AI Summary */}
              {orchestrationResponse.summary && (
                <div className="bg-gradient-to-r from-blue-50 to-purple-50 border border-blue-200 rounded-xl p-6 shadow-lg">
                  <h3 className="text-xl font-bold text-gray-800 mb-3 flex items-center">
                    <svg className="w-6 h-6 mr-2 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                    </svg>
                    AI Orchestration Summary
                  </h3>
                  <p className="text-gray-700 leading-relaxed italic">
                    "{orchestrationResponse.summary}"
                  </p>
                </div>
              )}
            </section>
          )}

          {/* Activity Log */}
          <section>
            <ActivityLog
              activities={activities}
              onClear={handleClearLog}
              onExport={handleExportLog}
            />
          </section>
        </main>

        {/* Footer */}
        <footer className="bg-white border-t border-gray-200 mt-16">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <div className="flex items-center justify-between text-sm text-gray-600">
              <p>
                Built with Vertex AI, Gemini 2.5, FastAPI, and React
              </p>
              <p>
                {activities.length} orchestration{activities.length !== 1 ? 's' : ''} logged
              </p>
            </div>
          </div>
        </footer>
      </div>
    </ErrorBoundary>
  );
}

export default App;

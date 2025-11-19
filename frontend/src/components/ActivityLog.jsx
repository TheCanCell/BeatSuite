import React, { useState } from 'react';
import PropTypes from 'prop-types';

/**
 * ActivityLog Component
 * Displays a log of ambient environment orchestrations
 * Shows history of patient states and AI recommendations
 *
 * @param {array} activities - Array of activity log entries
 * @param {function} onClear - Callback to clear the log
 * @param {function} onExport - Callback to export log data
 */
const ActivityLog = ({ activities = [], onClear, onExport }) => {
  const [isExpanded, setIsExpanded] = useState(true);
  const [filter, setFilter] = useState('all'); // all, valid, invalid

  // Format timestamp
  const formatTime = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    });
  };

  // Get filtered activities
  const filteredActivities = activities.filter(activity => {
    if (filter === 'all') return true;
    if (filter === 'valid') return activity.safety?.is_valid !== false;
    if (filter === 'invalid') return activity.safety?.is_valid === false;
    return true;
  });

  // Get activity icon based on type
  const getActivityIcon = (activity) => {
    if (activity.safety?.is_valid === false) {
      return (
        <div className="w-10 h-10 rounded-full bg-red-100 flex items-center justify-center">
          <svg className="w-5 h-5 text-red-600" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
          </svg>
        </div>
      );
    }
    return (
      <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center">
        <svg className="w-5 h-5 text-green-600" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
        </svg>
      </div>
    );
  };

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="bg-gray-50 border-b border-gray-200 p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold text-gray-800 flex items-center">
            <svg className="w-7 h-7 mr-2 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Activity Log
            <span className="ml-3 text-sm font-normal text-gray-500">
              ({filteredActivities.length} {filteredActivities.length === 1 ? 'entry' : 'entries'})
            </span>
          </h2>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="text-gray-600 hover:bg-gray-200 rounded-lg p-2 transition-colors"
          >
            <svg
              className={`w-6 h-6 transform transition-transform ${isExpanded ? 'rotate-180' : ''}`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
            </svg>
          </button>
        </div>

        {/* Filters & Actions */}
        <div className="flex flex-wrap items-center gap-3">
          {/* Filter Buttons */}
          <div className="flex gap-2">
            <button
              onClick={() => setFilter('all')}
              className={`
                px-3 py-1.5 text-sm font-medium rounded-lg transition-colors
                ${filter === 'all'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }
              `}
            >
              All
            </button>
            <button
              onClick={() => setFilter('valid')}
              className={`
                px-3 py-1.5 text-sm font-medium rounded-lg transition-colors
                ${filter === 'valid'
                  ? 'bg-green-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }
              `}
            >
              Valid
            </button>
            <button
              onClick={() => setFilter('invalid')}
              className={`
                px-3 py-1.5 text-sm font-medium rounded-lg transition-colors
                ${filter === 'invalid'
                  ? 'bg-red-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }
              `}
            >
              Invalid
            </button>
          </div>

          {/* Action Buttons */}
          <div className="flex gap-2 ml-auto">
            {onExport && activities.length > 0 && (
              <button
                onClick={onExport}
                className="px-3 py-1.5 text-sm font-medium text-blue-700 bg-blue-50 hover:bg-blue-100 rounded-lg transition-colors flex items-center"
              >
                <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                </svg>
                Export
              </button>
            )}
            {onClear && activities.length > 0 && (
              <button
                onClick={onClear}
                className="px-3 py-1.5 text-sm font-medium text-red-700 bg-red-50 hover:bg-red-100 rounded-lg transition-colors flex items-center"
              >
                <svg className="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
                Clear
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Activity List */}
      {isExpanded && (
        <div className="divide-y divide-gray-200 max-h-[600px] overflow-y-auto">
          {filteredActivities.length === 0 ? (
            <div className="text-center py-12 px-6">
              <svg className="w-16 h-16 mx-auto text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <p className="text-gray-500 text-sm font-medium">No activities recorded yet</p>
              <p className="text-gray-400 text-xs mt-1">
                {filter !== 'all' ? `No ${filter} activities found` : 'Start orchestrating to see logs here'}
              </p>
            </div>
          ) : (
            filteredActivities.map((activity, index) => (
              <div key={index} className="p-6 hover:bg-gray-50 transition-colors">
                <div className="flex items-start space-x-4">
                  {/* Icon */}
                  {getActivityIcon(activity)}

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    {/* Timestamp & Patient State */}
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-mono text-gray-500">
                        {formatTime(activity.timestamp)}
                      </span>
                      <div className="flex gap-2 text-xs">
                        <span className="px-2 py-0.5 bg-purple-100 text-purple-700 rounded">
                          {activity.patient_state?.age_group || 'N/A'}
                        </span>
                        <span className="px-2 py-0.5 bg-blue-100 text-blue-700 rounded">
                          HR: {activity.patient_state?.heart_rate || 'N/A'}
                        </span>
                        <span className="px-2 py-0.5 bg-green-100 text-green-700 rounded">
                          {activity.patient_state?.movement || 'N/A'}
                        </span>
                      </div>
                    </div>

                    {/* Orchestration Results */}
                    {activity.light && (
                      <div className="mb-2">
                        <span className="text-xs font-semibold text-gray-600 mr-2">💡 Light:</span>
                        <span className="text-sm text-gray-700">
                          {activity.light.color} at {activity.light.lux} lux
                        </span>
                      </div>
                    )}

                    {activity.music && activity.music.primary_track && (
                      <div className="mb-2">
                        <span className="text-xs font-semibold text-gray-600 mr-2">🎵 Music:</span>
                        <span className="text-sm text-gray-700">
                          {activity.music.primary_track.title} by {activity.music.primary_track.artist} ({activity.music.volume}% volume)
                        </span>
                      </div>
                    )}

                    {/* Summary */}
                    {activity.summary && (
                      <p className="text-sm text-gray-600 italic mt-2 line-clamp-2">
                        "{activity.summary}"
                      </p>
                    )}

                    {/* Error Message */}
                    {activity.safety?.is_valid === false && activity.safety?.message && (
                      <div className="mt-2 text-sm text-red-600 bg-red-50 rounded p-2 border-l-2 border-red-500">
                        ⚠️ {activity.safety.message}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
};

ActivityLog.propTypes = {
  activities: PropTypes.arrayOf(PropTypes.shape({
    timestamp: PropTypes.string,
    patient_state: PropTypes.object,
    safety: PropTypes.object,
    light: PropTypes.object,
    music: PropTypes.object,
    summary: PropTypes.string
  })),
  onClear: PropTypes.func,
  onExport: PropTypes.func
};

export default ActivityLog;

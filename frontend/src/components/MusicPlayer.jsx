import React, { useState } from 'react';
import PropTypes from 'prop-types';

/**
 * MusicPlayer Component
 * Displays music recommendations with YouTube embed player
 * Shows track info, volume, therapeutic reasoning
 *
 * @param {array} tracks - Array of music track objects
 * @param {number} volume - Recommended volume (0-100)
 * @param {string} reasoning - AI reasoning for music selection
 * @param {object} primaryTrack - Main recommended track
 */
const MusicPlayer = ({
  tracks = [],
  volume = 50,
  reasoning = '',
  primaryTrack = null
}) => {
  const [currentTrackIndex, setCurrentTrackIndex] = useState(0);
  const [isExpanded, setIsExpanded] = useState(true);

  const currentTrack = tracks[currentTrackIndex] || primaryTrack;

  // Volume indicator color
  const getVolumeColor = (vol) => {
    if (vol <= 30) return 'text-green-500';
    if (vol <= 60) return 'text-yellow-500';
    return 'text-orange-500';
  };

  // Volume bar color
  const getVolumeBarColor = (vol) => {
    if (vol <= 30) return 'bg-green-500';
    if (vol <= 60) return 'bg-yellow-500';
    return 'bg-orange-500';
  };

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-600 to-blue-600 p-6">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-white flex items-center">
            <svg className="w-7 h-7 mr-2" fill="currentColor" viewBox="0 0 20 20">
              <path d="M18 3a1 1 0 00-1.196-.98l-10 2A1 1 0 006 5v9.114A4.369 4.369 0 005 14c-1.657 0-3 .895-3 2s1.343 2 3 2 3-.895 3-2V7.82l8-1.6v5.894A4.37 4.37 0 0015 12c-1.657 0-3 .895-3 2s1.343 2 3 2 3-.895 3-2V3z" />
            </svg>
            Therapeutic Music
          </h2>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="text-white hover:bg-white hover:bg-opacity-20 rounded-lg p-2 transition-colors"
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

        {/* Volume Indicator */}
        <div className="mt-4 flex items-center">
          <svg className={`w-5 h-5 mr-2 ${getVolumeColor(volume)}`} fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M9.383 3.076A1 1 0 0110 4v12a1 1 0 01-1.707.707L4.586 13H2a1 1 0 01-1-1V8a1 1 0 011-1h2.586l3.707-3.707a1 1 0 011.09-.217zM14.657 2.929a1 1 0 011.414 0A9.972 9.972 0 0119 10a9.972 9.972 0 01-2.929 7.071 1 1 0 01-1.414-1.414A7.971 7.971 0 0017 10c0-2.21-.894-4.208-2.343-5.657a1 1 0 010-1.414zm-2.829 2.828a1 1 0 011.415 0A5.983 5.983 0 0115 10a5.984 5.984 0 01-1.757 4.243 1 1 0 01-1.415-1.415A3.984 3.984 0 0013 10a3.983 3.983 0 00-1.172-2.828 1 1 0 010-1.415z" clipRule="evenodd" />
          </svg>
          <span className="text-white text-sm font-medium">Recommended Volume: {volume}%</span>
          <div className="ml-3 flex-1 max-w-xs">
            <div className="w-full bg-white bg-opacity-30 rounded-full h-2">
              <div
                className={`h-full rounded-full ${getVolumeBarColor(volume)} transition-all duration-500`}
                style={{ width: `${volume}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Expanded Content */}
      {isExpanded && (
        <div className="p-6">
          {/* Current Track Info */}
          {currentTrack && (
            <div className="mb-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-xl font-bold text-gray-800">{currentTrack.title || 'No track selected'}</h3>
                  <p className="text-gray-600">{currentTrack.artist || ''}</p>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {currentTrack.genre && (
                      <span className="px-2 py-1 bg-purple-100 text-purple-700 text-xs font-medium rounded">
                        {currentTrack.genre}
                      </span>
                    )}
                    {currentTrack.tempo_bpm && (
                      <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs font-medium rounded">
                        {currentTrack.tempo_bpm} BPM
                      </span>
                    )}
                    {currentTrack.energy_level && (
                      <span className="px-2 py-1 bg-green-100 text-green-700 text-xs font-medium rounded capitalize">
                        {currentTrack.energy_level.replace('_', ' ')}
                      </span>
                    )}
                  </div>
                  {currentTrack.therapeutic_tags && currentTrack.therapeutic_tags.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-2">
                      {currentTrack.therapeutic_tags.map((tag, idx) => (
                        <span key={idx} className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
                          {tag}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* YouTube Player */}
              {currentTrack.youtube_id && (
                <div className="relative pt-[56.25%] rounded-lg overflow-hidden shadow-lg bg-black">
                  <iframe
                    className="absolute top-0 left-0 w-full h-full"
                    src={`https://www.youtube.com/embed/${currentTrack.youtube_id}?autoplay=0&rel=0`}
                    title={currentTrack.title}
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowFullScreen
                  />
                </div>
              )}
            </div>
          )}

          {/* Track List */}
          {tracks.length > 1 && (
            <div className="mb-6">
              <h4 className="text-sm font-semibold text-gray-700 mb-3">Playlist ({tracks.length} tracks)</h4>
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {tracks.map((track, index) => (
                  <button
                    key={index}
                    onClick={() => setCurrentTrackIndex(index)}
                    className={`
                      w-full text-left p-3 rounded-lg transition-all
                      ${index === currentTrackIndex
                        ? 'bg-blue-50 border-2 border-blue-500 shadow-md'
                        : 'bg-gray-50 border border-gray-200 hover:bg-gray-100'
                      }
                    `}
                  >
                    <div className="flex items-center">
                      <div className={`
                        w-8 h-8 rounded-full flex items-center justify-center mr-3
                        ${index === currentTrackIndex ? 'bg-blue-500 text-white' : 'bg-gray-300 text-gray-600'}
                      `}>
                        {index === currentTrackIndex ? (
                          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                            <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM9.555 7.168A1 1 0 008 8v4a1 1 0 001.555.832l3-2a1 1 0 000-1.664l-3-2z" clipRule="evenodd" />
                          </svg>
                        ) : (
                          <span className="text-xs font-bold">{index + 1}</span>
                        )}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="font-medium text-gray-800 truncate">{track.title}</div>
                        <div className="text-xs text-gray-500 truncate">{track.artist}</div>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* AI Reasoning */}
          {reasoning && (
            <div className="bg-blue-50 border-l-4 border-blue-500 rounded-r-lg p-4">
              <div className="flex items-start">
                <svg className="w-5 h-5 text-blue-500 mr-3 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                </svg>
                <div>
                  <h4 className="text-sm font-semibold text-blue-900 mb-1">AI Therapeutic Analysis</h4>
                  <p className="text-sm text-blue-800 leading-relaxed">{reasoning}</p>
                </div>
              </div>
            </div>
          )}

          {/* Empty State */}
          {!currentTrack && tracks.length === 0 && (
            <div className="text-center py-12">
              <svg className="w-16 h-16 mx-auto text-gray-300 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
              </svg>
              <p className="text-gray-500 text-sm">No music recommendations yet</p>
              <p className="text-gray-400 text-xs mt-1">Select a patient state to get music suggestions</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

MusicPlayer.propTypes = {
  tracks: PropTypes.arrayOf(PropTypes.shape({
    title: PropTypes.string,
    artist: PropTypes.string,
    youtube_id: PropTypes.string,
    genre: PropTypes.string,
    tempo_bpm: PropTypes.number,
    energy_level: PropTypes.string,
    therapeutic_tags: PropTypes.arrayOf(PropTypes.string),
    reasoning: PropTypes.string
  })),
  volume: PropTypes.number,
  reasoning: PropTypes.string,
  primaryTrack: PropTypes.object
};

export default MusicPlayer;

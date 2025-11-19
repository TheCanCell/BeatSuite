import React from 'react';
import PropTypes from 'prop-types';

/**
 * PresetButtons Component
 * Displays preset scenario buttons for quick state selection
 *
 * @param {function} onPresetSelect - Callback when preset is selected (receives preset object)
 * @param {boolean} disabled - Whether buttons are disabled
 * @param {object} selectedPreset - Currently selected preset
 */
const PresetButtons = ({ onPresetSelect, disabled = false, selectedPreset = null }) => {
  // Preset scenarios matching backend presets
  const presets = [
    {
      name: 'Sleeping Infant',
      description: 'Infant (0-1 year) in deep sleep',
      icon: '👶',
      color: 'from-blue-400 to-blue-600',
      patient_state: {
        age_group: '0-1',
        heart_rate: '40-50',
        movement: 'M1',
        medical_context: 'typical'
      }
    },
    {
      name: 'Resting Toddler',
      description: 'Toddler (1-3 years) resting quietly',
      icon: '🧒',
      color: 'from-green-400 to-green-600',
      patient_state: {
        age_group: '1-3',
        heart_rate: '50-70',
        movement: 'M2',
        medical_context: 'typical'
      }
    },
    {
      name: 'Active Child',
      description: 'School-age child (7-10 years) playing actively',
      icon: '⚽',
      color: 'from-yellow-400 to-orange-500',
      patient_state: {
        age_group: '7-10',
        heart_rate: '90-110',
        movement: 'M4',
        medical_context: 'typical'
      }
    },
    {
      name: 'Anxious Teen',
      description: 'Teenager (10-15 years) experiencing anxiety',
      icon: '😰',
      color: 'from-purple-400 to-purple-600',
      patient_state: {
        age_group: '10-15',
        heart_rate: '70-90',
        movement: 'M2',
        medical_context: 'anxiety'
      }
    },
    {
      name: 'Post-Surgery Recovery',
      description: 'Preschool child (3-7 years) recovering from surgery',
      icon: '🏥',
      color: 'from-pink-400 to-pink-600',
      patient_state: {
        age_group: '3-7',
        heart_rate: '50-70',
        movement: 'M1',
        medical_context: 'post_surgery'
      }
    }
  ];

  const isPresetSelected = (preset) => {
    if (!selectedPreset) return false;
    return selectedPreset.name === preset.name;
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
      <h2 className="text-2xl font-bold text-gray-800 mb-2">Quick Scenarios</h2>
      <p className="text-sm text-gray-600 mb-6">Select a preset scenario to quickly configure the ambient environment</p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {presets.map((preset, index) => (
          <button
            key={index}
            onClick={() => !disabled && onPresetSelect(preset)}
            disabled={disabled}
            className={`
              relative overflow-hidden rounded-xl p-5 text-left transition-all duration-300
              ${isPresetSelected(preset)
                ? 'ring-4 ring-blue-500 ring-offset-2 scale-105 shadow-2xl'
                : 'hover:scale-105 hover:shadow-xl'
              }
              ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
            `}
          >
            {/* Gradient Background */}
            <div className={`absolute inset-0 bg-gradient-to-br ${preset.color} opacity-90`} />

            {/* Content */}
            <div className="relative z-10">
              {/* Icon & Name */}
              <div className="flex items-start justify-between mb-3">
                <div className="text-4xl mb-2">{preset.icon}</div>
                {isPresetSelected(preset) && (
                  <div className="bg-white rounded-full p-1">
                    <svg className="w-5 h-5 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                  </div>
                )}
              </div>

              <h3 className="text-lg font-bold text-white mb-1">{preset.name}</h3>
              <p className="text-sm text-white text-opacity-90 mb-3">{preset.description}</p>

              {/* State Info */}
              <div className="flex flex-wrap gap-2 text-xs">
                <span className="bg-white bg-opacity-30 text-white px-2 py-1 rounded backdrop-blur-sm">
                  {preset.patient_state.age_group}
                </span>
                <span className="bg-white bg-opacity-30 text-white px-2 py-1 rounded backdrop-blur-sm">
                  HR: {preset.patient_state.heart_rate}
                </span>
                <span className="bg-white bg-opacity-30 text-white px-2 py-1 rounded backdrop-blur-sm">
                  {preset.patient_state.movement}
                </span>
                {preset.patient_state.medical_context !== 'typical' && (
                  <span className="bg-white bg-opacity-40 text-white px-2 py-1 rounded backdrop-blur-sm font-semibold">
                    {preset.patient_state.medical_context.replace('_', ' ').toUpperCase()}
                  </span>
                )}
              </div>
            </div>

            {/* Hover Effect Overlay */}
            <div className={`
              absolute inset-0 bg-white opacity-0 transition-opacity duration-300
              ${!disabled && !isPresetSelected(preset) ? 'hover:opacity-10' : ''}
            `} />
          </button>
        ))}
      </div>

      {/* Info Footer */}
      <div className="mt-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
        <div className="flex items-start">
          <svg className="w-5 h-5 text-blue-600 mr-2 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
          </svg>
          <p className="text-xs text-blue-800">
            <strong>Tip:</strong> Presets are validated scenarios designed for common patient situations.
            Click a preset to automatically configure the ambient environment, or use the manual controls below for custom states.
          </p>
        </div>
      </div>
    </div>
  );
};

PresetButtons.propTypes = {
  onPresetSelect: PropTypes.func.isRequired,
  disabled: PropTypes.bool,
  selectedPreset: PropTypes.object
};

export default PresetButtons;

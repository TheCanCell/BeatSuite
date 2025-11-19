import React, { useState, useEffect } from 'react';
import PropTypes from 'prop-types';

/**
 * StateController Component
 * Provides segmented button controls for patient state parameters
 * Validates HR-movement correlation (must be within ±1 bin)
 *
 * @param {function} onStateChange - Callback when state changes (receives state object)
 * @param {object} initialState - Initial state values
 * @param {boolean} disabled - Whether controls are disabled
 */
const StateController = ({ onStateChange, initialState = {}, disabled = false }) => {
  const [ageGroup, setAgeGroup] = useState(initialState.age_group || '3-7');
  const [heartRate, setHeartRate] = useState(initialState.heart_rate || '70-90');
  const [movement, setMovement] = useState(initialState.movement || 'M3');
  const [medicalContext, setMedicalContext] = useState(initialState.medical_context || 'typical');
  const [validationError, setValidationError] = useState(null);

  // Age groups
  const ageGroups = [
    { value: '0-1', label: 'Infant', description: '0-1 year' },
    { value: '1-3', label: 'Toddler', description: '1-3 years' },
    { value: '3-7', label: 'Preschool', description: '3-7 years' },
    { value: '7-10', label: 'School', description: '7-10 years' },
    { value: '10-15', label: 'Teen', description: '10-15 years' }
  ];

  // Heart rate bins (correlate with movement)
  const heartRateBins = [
    { value: '40-50', label: 'BIN 0', description: 'Very Low (sleeping)', bin: 0 },
    { value: '50-70', label: 'BIN 1', description: 'Low (resting)', bin: 1 },
    { value: '70-90', label: 'BIN 2', description: 'Normal (quiet)', bin: 2 },
    { value: '90-110', label: 'BIN 3', description: 'Elevated (moderate)', bin: 3 },
    { value: '110-130', label: 'BIN 4', description: 'High (active)', bin: 4 }
  ];

  // Movement bins
  const movementBins = [
    { value: 'M1', label: 'M1', description: 'Minimal (sleeping)', bin: 0 },
    { value: 'M2', label: 'M2', description: 'Light (resting)', bin: 1 },
    { value: 'M3', label: 'M3', description: 'Moderate (sitting)', bin: 2 },
    { value: 'M4', label: 'M4', description: 'Active (walking)', bin: 3 },
    { value: 'M5', label: 'M5', description: 'High (running)', bin: 4 }
  ];

  // Medical contexts
  const medicalContexts = [
    { value: 'typical', label: 'Typical', description: 'Normal condition' },
    { value: 'anxiety', label: 'Anxiety', description: 'Experiencing anxiety' },
    { value: 'post_surgery', label: 'Post-Surgery', description: 'Recovery' },
    { value: 'pain', label: 'Pain', description: 'In pain' },
    { value: 'nausea', label: 'Nausea', description: 'Experiencing nausea' },
    { value: 'insomnia', label: 'Insomnia', description: 'Difficulty sleeping' },
    { value: 'agitation', label: 'Agitation', description: 'Agitated/restless' }
  ];

  // Get bin index for heart rate
  const getHeartRateBin = (hr) => {
    const bin = heartRateBins.find(b => b.value === hr);
    return bin ? bin.bin : -1;
  };

  // Get bin index for movement
  const getMovementBin = (mv) => {
    const bin = movementBins.find(b => b.value === mv);
    return bin ? bin.bin : -1;
  };

  // Validate HR-movement correlation
  const validateCorrelation = (hr, mv) => {
    const hrBin = getHeartRateBin(hr);
    const mvBin = getMovementBin(mv);

    if (hrBin === -1 || mvBin === -1) {
      return { valid: false, message: 'Invalid bin values' };
    }

    const diff = Math.abs(hrBin - mvBin);

    if (diff > 1) {
      return {
        valid: false,
        message: `Invalid state: HR bin ${hrBin} (${hr}) and Movement bin ${mvBin} (${mv}) must be within ±1 bin.`
      };
    }

    return { valid: true, message: null };
  };

  // Effect to validate and notify parent of state changes
  useEffect(() => {
    const validation = validateCorrelation(heartRate, movement);
    setValidationError(validation.valid ? null : validation.message);

    if (validation.valid && onStateChange) {
      onStateChange({
        age_group: ageGroup,
        heart_rate: heartRate,
        movement: movement,
        medical_context: medicalContext,
        isValid: true
      });
    } else if (!validation.valid && onStateChange) {
      onStateChange({
        age_group: ageGroup,
        heart_rate: heartRate,
        movement: movement,
        medical_context: medicalContext,
        isValid: false,
        error: validation.message
      });
    }
  }, [ageGroup, heartRate, movement, medicalContext, onStateChange]);

  // Segmented button component
  const SegmentedControl = ({ label, options, value, onChange, error }) => (
    <div className="mb-6">
      <label className="block text-sm font-semibold text-gray-700 mb-2">
        {label}
      </label>
      <div className="flex flex-wrap gap-2">
        {options.map((option) => (
          <button
            key={option.value}
            onClick={() => !disabled && onChange(option.value)}
            disabled={disabled}
            className={`
              px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200
              ${value === option.value
                ? 'bg-blue-600 text-white shadow-md scale-105'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }
              ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer hover:shadow-sm'}
              ${error ? 'ring-2 ring-red-400' : ''}
            `}
            title={option.description}
          >
            <div className="flex flex-col items-center">
              <span className="font-bold">{option.label}</span>
              <span className="text-xs opacity-80 mt-0.5">{option.description}</span>
            </div>
          </button>
        ))}
      </div>
    </div>
  );

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Patient State Controller</h2>

      {/* Validation Error Banner */}
      {validationError && (
        <div className="mb-6 p-4 bg-red-50 border-l-4 border-red-500 rounded-r-lg">
          <div className="flex items-start">
            <svg className="w-5 h-5 text-red-500 mt-0.5 mr-3" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
            </svg>
            <div>
              <h3 className="text-sm font-semibold text-red-800">Invalid State Combination</h3>
              <p className="text-sm text-red-700 mt-1">{validationError}</p>
              <p className="text-xs text-red-600 mt-2">
                💡 Tip: Heart rate and movement bins must be within ±1 of each other for a valid physiological state.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Age Group */}
      <SegmentedControl
        label="Age Group"
        options={ageGroups}
        value={ageGroup}
        onChange={setAgeGroup}
      />

      {/* Heart Rate */}
      <SegmentedControl
        label="Heart Rate (BPM)"
        options={heartRateBins}
        value={heartRate}
        onChange={setHeartRate}
        error={validationError}
      />

      {/* Movement */}
      <SegmentedControl
        label="Movement Level"
        options={movementBins}
        value={movement}
        onChange={setMovement}
        error={validationError}
      />

      {/* Medical Context */}
      <SegmentedControl
        label="Medical Context"
        options={medicalContexts}
        value={medicalContext}
        onChange={setMedicalContext}
      />

      {/* Status Indicator */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-600">Status:</span>
          <div className="flex items-center">
            <div className={`w-3 h-3 rounded-full mr-2 ${validationError ? 'bg-red-500' : 'bg-green-500'}`}></div>
            <span className={`text-sm font-semibold ${validationError ? 'text-red-600' : 'text-green-600'}`}>
              {validationError ? 'Invalid' : 'Valid'}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};

StateController.propTypes = {
  onStateChange: PropTypes.func,
  initialState: PropTypes.shape({
    age_group: PropTypes.string,
    heart_rate: PropTypes.string,
    movement: PropTypes.string,
    medical_context: PropTypes.string
  }),
  disabled: PropTypes.bool
};

export default StateController;

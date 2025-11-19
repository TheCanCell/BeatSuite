import React, { useState, useEffect, useMemo } from 'react';
import PropTypes from 'prop-types';

/**
 * LampVisualizer Component
 * Displays an animated lamp that changes color and brightness
 * Features 3D glow effects and smooth transitions
 *
 * @param {string} color - Hex color code (e.g., "#4FC3F7")
 * @param {number} lux - Illuminance value (0-10000)
 * @param {string} reasoning - Agent's reasoning for lighting choice
 * @param {number} transitionSeconds - Transition duration (default: 2)
 */
const LampVisualizer = ({
  color = '#FFFFFF',
  lux = 500,
  reasoning = '',
  transitionSeconds = 2
}) => {
  const [isAnimating, setIsAnimating] = useState(false);

  // Calculate glow intensity (0-1) based on lux
  const glowIntensity = useMemo(() => {
    return Math.min(Math.max(lux / 1000, 0.1), 1);
  }, [lux]);

  // Calculate brightness percentage
  const brightnessPercent = useMemo(() => {
    return Math.round((lux / 1000) * 100);
  }, [lux]);

  // Darken color for gradient effect
  const darkenColor = (hexColor, percent) => {
    const num = parseInt(hexColor.replace('#', ''), 16);
    const r = Math.max(0, ((num >> 16) & 0xff) * (1 - percent / 100));
    const g = Math.max(0, ((num >> 8) & 0xff) * (1 - percent / 100));
    const b = Math.max(0, (num & 0xff) * (1 - percent / 100));
    return `#${Math.round(r).toString(16).padStart(2, '0')}${Math.round(g).toString(16).padStart(2, '0')}${Math.round(b).toString(16).padStart(2, '0')}`;
  };

  // Lighten color for highlight
  const lightenColor = (hexColor, percent) => {
    const num = parseInt(hexColor.replace('#', ''), 16);
    const r = Math.min(255, ((num >> 16) & 0xff) + (255 - ((num >> 16) & 0xff)) * (percent / 100));
    const g = Math.min(255, ((num >> 8) & 0xff) + (255 - ((num >> 8) & 0xff)) * (percent / 100));
    const b = Math.min(255, (num & 0xff) + (255 - (num & 0xff)) * (percent / 100));
    return `#${Math.round(r).toString(16).padStart(2, '0')}${Math.round(g).toString(16).padStart(2, '0')}${Math.round(b).toString(16).padStart(2, '0')}`;
  };

  // Trigger animation on color/lux change
  useEffect(() => {
    setIsAnimating(true);
    const timer = setTimeout(() => setIsAnimating(false), transitionSeconds * 1000);
    return () => clearTimeout(timer);
  }, [color, lux, transitionSeconds]);

  // Lamp style with gradient and glow
  const lampStyle = {
    background: `radial-gradient(circle at 30% 30%, ${lightenColor(color, 40)}, ${color} 50%, ${darkenColor(color, 30)} 100%)`,
    boxShadow: `
      0 0 ${40 * glowIntensity}px ${color},
      0 0 ${80 * glowIntensity}px ${color},
      inset 0 0 ${30 * glowIntensity}px ${lightenColor(color, 20)},
      0 ${10 * glowIntensity}px ${60 * glowIntensity}px rgba(0, 0, 0, 0.3)
    `,
    transition: `all ${transitionSeconds}s ease-in-out`,
    transform: isAnimating ? 'scale(1.05)' : 'scale(1)'
  };

  // Base style
  const lampBaseStyle = {
    background: `linear-gradient(180deg, #4a5568 0%, #2d3748 100%)`,
    boxShadow: `0 4px 6px rgba(0, 0, 0, 0.3), inset 0 2px 4px rgba(255, 255, 255, 0.1)`
  };

  return (
    <div className="bg-gradient-to-br from-gray-800 to-gray-900 rounded-xl shadow-2xl p-8 border border-gray-700">
      <h2 className="text-2xl font-bold text-white mb-6 text-center">Therapeutic Lighting</h2>

      {/* Lamp Container */}
      <div className="flex flex-col items-center justify-center mb-6">
        {/* Lamp Bulb with 3D Glow */}
        <div className="relative">
          {/* Pulse animation ring */}
          <div
            className={`absolute inset-0 rounded-full ${glowIntensity > 0.5 ? 'animate-ping' : ''}`}
            style={{
              backgroundColor: color,
              opacity: glowIntensity * 0.2,
              animationDuration: '3s'
            }}
          />

          {/* Main lamp bulb */}
          <div
            className="relative w-48 h-48 rounded-full"
            style={lampStyle}
          >
            {/* Shine effect */}
            <div
              className="absolute top-6 left-6 w-16 h-16 rounded-full bg-white opacity-30 blur-xl"
              style={{ transition: `opacity ${transitionSeconds}s ease-in-out` }}
            />
          </div>
        </div>

        {/* Lamp Base */}
        <div
          className="w-32 h-8 rounded-b-full mt-2"
          style={lampBaseStyle}
        />
        <div className="w-24 h-4 bg-gray-700 rounded-full mt-1 shadow-inner" />
      </div>

      {/* Lighting Info */}
      <div className="space-y-4">
        {/* Color & Brightness */}
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-xs text-gray-400 mb-1">Color</div>
            <div className="flex items-center">
              <div
                className="w-6 h-6 rounded border-2 border-white shadow-lg mr-2"
                style={{ backgroundColor: color }}
              />
              <span className="text-sm font-mono font-semibold text-white">{color}</span>
            </div>
          </div>

          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-xs text-gray-400 mb-1">Brightness</div>
            <div className="flex items-center">
              <svg className="w-5 h-5 text-yellow-400 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z" clipRule="evenodd" />
              </svg>
              <span className="text-sm font-semibold text-white">{brightnessPercent}%</span>
              <span className="text-xs text-gray-400 ml-1">({lux} lux)</span>
            </div>
          </div>
        </div>

        {/* Reasoning */}
        {reasoning && (
          <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
            <div className="text-xs text-gray-400 mb-2 flex items-center">
              <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
              AI Reasoning
            </div>
            <p className="text-sm text-gray-200 leading-relaxed">{reasoning}</p>
          </div>
        )}

        {/* Brightness Bar */}
        <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
          <div className="text-xs text-gray-400 mb-2">Intensity</div>
          <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-1000 ease-out"
              style={{
                width: `${brightnessPercent}%`,
                background: `linear-gradient(90deg, ${darkenColor(color, 20)}, ${color})`,
                boxShadow: `0 0 8px ${color}`
              }}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

LampVisualizer.propTypes = {
  color: PropTypes.string,
  lux: PropTypes.number,
  reasoning: PropTypes.string,
  transitionSeconds: PropTypes.number
};

export default LampVisualizer;

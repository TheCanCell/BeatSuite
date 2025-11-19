import React from 'react';
import PropTypes from 'prop-types';

/**
 * LoadingSpinner Component
 * Displays an animated loading spinner for async operations
 *
 * @param {string} message - Optional loading message to display
 * @param {string} size - Size of spinner: 'sm', 'md', 'lg' (default: 'md')
 */
const LoadingSpinner = ({ message = 'Processing...', size = 'md' }) => {
  const sizeClasses = {
    sm: 'w-6 h-6 border-2',
    md: 'w-12 h-12 border-3',
    lg: 'w-16 h-16 border-4'
  };

  const spinnerClass = sizeClasses[size] || sizeClasses.md;

  return (
    <div className="flex flex-col items-center justify-center p-8">
      <div className={`${spinnerClass} border-blue-500 border-t-transparent rounded-full animate-spin`}></div>
      {message && (
        <p className="mt-4 text-gray-600 text-sm font-medium animate-pulse">
          {message}
        </p>
      )}
    </div>
  );
};

LoadingSpinner.propTypes = {
  message: PropTypes.string,
  size: PropTypes.oneOf(['sm', 'md', 'lg'])
};

export default LoadingSpinner;

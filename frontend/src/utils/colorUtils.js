/**
 * Color Utility Functions
 * Helper functions for color manipulation and conversion
 */

/**
 * Validate hex color format
 * @param {string} hex - Hex color code
 * @returns {boolean} - True if valid hex color
 */
export const isValidHexColor = (hex) => {
  return /^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$/.test(hex);
};

/**
 * Darken a hex color by a percentage
 * @param {string} hexColor - Hex color code (e.g., "#4FC3F7")
 * @param {number} percent - Percentage to darken (0-100)
 * @returns {string} - Darkened hex color
 */
export const darkenColor = (hexColor, percent) => {
  if (!isValidHexColor(hexColor)) return hexColor;

  const num = parseInt(hexColor.replace('#', ''), 16);
  const r = Math.max(0, ((num >> 16) & 0xff) * (1 - percent / 100));
  const g = Math.max(0, ((num >> 8) & 0xff) * (1 - percent / 100));
  const b = Math.max(0, (num & 0xff) * (1 - percent / 100));

  return `#${Math.round(r).toString(16).padStart(2, '0')}${Math.round(g).toString(16).padStart(2, '0')}${Math.round(b).toString(16).padStart(2, '0')}`;
};

/**
 * Lighten a hex color by a percentage
 * @param {string} hexColor - Hex color code
 * @param {number} percent - Percentage to lighten (0-100)
 * @returns {string} - Lightened hex color
 */
export const lightenColor = (hexColor, percent) => {
  if (!isValidHexColor(hexColor)) return hexColor;

  const num = parseInt(hexColor.replace('#', ''), 16);
  const r = Math.min(255, ((num >> 16) & 0xff) + (255 - ((num >> 16) & 0xff)) * (percent / 100));
  const g = Math.min(255, ((num >> 8) & 0xff) + (255 - ((num >> 8) & 0xff)) * (percent / 100));
  const b = Math.min(255, (num & 0xff) + (255 - (num & 0xff)) * (percent / 100));

  return `#${Math.round(r).toString(16).padStart(2, '0')}${Math.round(g).toString(16).padStart(2, '0')}${Math.round(b).toString(16).padStart(2, '0')}`;
};

/**
 * Convert hex to RGB
 * @param {string} hex - Hex color code
 * @returns {Object} - RGB object {r, g, b}
 */
export const hexToRgb = (hex) => {
  if (!isValidHexColor(hex)) return null;

  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
  return result ? {
    r: parseInt(result[1], 16),
    g: parseInt(result[2], 16),
    b: parseInt(result[3], 16)
  } : null;
};

/**
 * Convert RGB to hex
 * @param {number} r - Red (0-255)
 * @param {number} g - Green (0-255)
 * @param {number} b - Blue (0-255)
 * @returns {string} - Hex color code
 */
export const rgbToHex = (r, g, b) => {
  return `#${((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1)}`;
};

/**
 * Get color name from hex (simplified)
 * @param {string} hex - Hex color code
 * @returns {string} - Color name
 */
export const getColorName = (hex) => {
  const rgb = hexToRgb(hex);
  if (!rgb) return 'Unknown';

  const { r, g, b } = rgb;

  // Simple color categorization
  if (r > 200 && g < 100 && b < 100) return 'Red';
  if (r < 100 && g > 200 && b < 100) return 'Green';
  if (r < 100 && g < 100 && b > 200) return 'Blue';
  if (r > 200 && g > 200 && b < 100) return 'Yellow';
  if (r > 200 && g < 100 && b > 200) return 'Magenta';
  if (r < 100 && g > 200 && b > 200) return 'Cyan';
  if (r > 200 && g > 200 && b > 200) return 'White';
  if (r < 50 && g < 50 && b < 50) return 'Black';
  if (r > 150 && g > 100 && b < 100) return 'Orange';
  if (r > 150 && g < 150 && b > 150) return 'Purple';

  return 'Mixed';
};

/**
 * Get luminance of a color (perceived brightness)
 * @param {string} hex - Hex color code
 * @returns {number} - Luminance value (0-1)
 */
export const getLuminance = (hex) => {
  const rgb = hexToRgb(hex);
  if (!rgb) return 0.5;

  const { r, g, b } = rgb;

  // Relative luminance formula
  const [rs, gs, bs] = [r, g, b].map(val => {
    val /= 255;
    return val <= 0.03928 ? val / 12.92 : Math.pow((val + 0.055) / 1.055, 2.4);
  });

  return 0.2126 * rs + 0.7152 * gs + 0.0722 * bs;
};

/**
 * Determine if a color is light or dark
 * @param {string} hex - Hex color code
 * @returns {string} - 'light' or 'dark'
 */
export const getColorBrightness = (hex) => {
  return getLuminance(hex) > 0.5 ? 'light' : 'dark';
};

/**
 * Get contrasting text color (black or white) for a background
 * @param {string} backgroundColor - Hex color code
 * @returns {string} - '#000000' or '#FFFFFF'
 */
export const getContrastingTextColor = (backgroundColor) => {
  return getColorBrightness(backgroundColor) === 'light' ? '#000000' : '#FFFFFF';
};

export default {
  isValidHexColor,
  darkenColor,
  lightenColor,
  hexToRgb,
  rgbToHex,
  getColorName,
  getLuminance,
  getColorBrightness,
  getContrastingTextColor
};

/**
 * JWT utility helpers.
 *
 * Wraps `jsonwebtoken` to provide a consistent interface across the app.
 *
 * Environment variables
 * ─────────────────────
 * JWT_SECRET   – required; secret key used to sign tokens.
 * JWT_EXPIRES_IN – optional; token lifetime (default "7d").
 */

'use strict';

const jwt = require('jsonwebtoken');

const JWT_SECRET = process.env.JWT_SECRET || 'change-me-in-production';
const JWT_EXPIRES_IN = process.env.JWT_EXPIRES_IN || '7d';

/**
 * Sign a JWT containing the given payload.
 *
 * @param {object} payload  Data to embed in the token (e.g. { userId, email }).
 * @returns {string}        Signed JWT string.
 */
function signToken(payload) {
  return jwt.sign(payload, JWT_SECRET, { expiresIn: JWT_EXPIRES_IN });
}

/**
 * Verify and decode a JWT.
 *
 * @param {string} token
 * @returns {object}  Decoded payload.
 * @throws {JsonWebTokenError|TokenExpiredError}
 */
function verifyToken(token) {
  return jwt.verify(token, JWT_SECRET);
}

module.exports = { signToken, verifyToken };

/**
 * Password hashing and verification utilities using bcrypt.
 *
 * Security notes
 * ──────────────
 * • SALT_ROUNDS = 12  →  ~300 ms on a modern CPU.  Increase to 13-14 for
 *   servers that can afford the extra latency.
 * • Never store plain-text passwords.  Only `hashedPassword` (the result of
 *   `hashPassword`) is ever written to the database.
 * • `verifyPassword` uses bcrypt's constant-time comparison, which prevents
 *   timing-based side-channel attacks.
 */

'use strict';

const bcrypt = require('bcrypt');

const SALT_ROUNDS = 12;

/**
 * Hash a plain-text password.
 *
 * @param {string} plainText  The raw password provided by the user.
 * @returns {Promise<string>} The bcrypt hash to store in the database.
 */
async function hashPassword(plainText) {
  if (typeof plainText !== 'string' || plainText.length === 0) {
    throw new TypeError('plainText must be a non-empty string');
  }
  return bcrypt.hash(plainText, SALT_ROUNDS);
}

/**
 * Verify a plain-text password against a stored bcrypt hash.
 *
 * @param {string} plainText    The password to check.
 * @param {string} storedHash   The bcrypt hash retrieved from the database.
 * @returns {Promise<boolean>}  true if the password matches, false otherwise.
 */
async function verifyPassword(plainText, storedHash) {
  if (typeof plainText !== 'string' || typeof storedHash !== 'string') {
    return false;
  }
  return bcrypt.compare(plainText, storedHash);
}

module.exports = { hashPassword, verifyPassword };

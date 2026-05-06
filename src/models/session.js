/**
 * Session model – manages server-side session tokens in the `sessions` table.
 *
 * This module provides a server-side token store that works alongside (or
 * instead of) stateless JWTs.  Persisting tokens in the database means a
 * logout can truly invalidate a token before it expires, which is impossible
 * with pure stateless JWTs.
 *
 * Strategy:
 *  • On login  → generateSession()  creates a random opaque token and stores
 *                it with an expiry date.
 *  • On each request → findValidSession() looks up the token and rejects it
 *                if it is missing or expired.
 *  • On logout → deleteSession() removes the row so the token can never be
 *                reused.
 */

'use strict';

const crypto = require('crypto');
const prisma = require('../db/client');

/** Default session lifetime: 7 days (milliseconds). */
const SESSION_TTL_MS = 7 * 24 * 60 * 60 * 1000;

/**
 * Generate a cryptographically random, URL-safe session token.
 * @returns {string} 48-byte hex string (96 characters).
 */
function _generateToken() {
  return crypto.randomBytes(48).toString('hex');
}

/**
 * Create a new session for a user.
 *
 * @param {string} userId
 * @param {object} [options]
 * @param {number} [options.ttlMs]   Token lifetime in milliseconds.
 * @returns {Promise<object>}  The created session (includes the raw token).
 */
async function createSession(userId, { ttlMs = SESSION_TTL_MS } = {}) {
  const token = _generateToken();
  const expiresAt = new Date(Date.now() + ttlMs);

  return prisma.session.create({
    data: { token, userId, expiresAt },
  });
}

/**
 * Look up a session by token and verify it has not expired.
 *
 * @param {string} token
 * @returns {Promise<object|null>}  The session row (with nested `user`),
 *                                  or null if the token is invalid/expired.
 */
async function findValidSession(token) {
  const session = await prisma.session.findUnique({
    where: { token },
    include: {
      user: {
        select: {
          id: true,
          email: true,
          createdAt: true,
          updatedAt: true,
        },
      },
    },
  });

  if (!session) return null;

  // Treat expired sessions as non-existent
  if (session.expiresAt < new Date()) {
    // Clean up lazily – fire and forget
    prisma.session.delete({ where: { id: session.id } }).catch(() => {});
    return null;
  }

  return session;
}

/**
 * Delete a session (logout).
 *
 * @param {string} token
 * @returns {Promise<boolean>}  true if a row was deleted, false otherwise.
 */
async function deleteSession(token) {
  try {
    await prisma.session.delete({ where: { token } });
    return true;
  } catch {
    // Session did not exist – not an error for the caller
    return false;
  }
}

/**
 * Delete all sessions belonging to a user (e.g. "log out everywhere").
 *
 * @param {string} userId
 * @returns {Promise<number>}  Number of sessions deleted.
 */
async function deleteAllUserSessions(userId) {
  const result = await prisma.session.deleteMany({ where: { userId } });
  return result.count;
}

/**
 * Purge all expired sessions from the database.
 * Call this periodically (e.g. via a cron job) to keep the table small.
 *
 * @returns {Promise<number>}  Number of sessions deleted.
 */
async function purgeExpiredSessions() {
  const result = await prisma.session.deleteMany({
    where: { expiresAt: { lt: new Date() } },
  });
  return result.count;
}

module.exports = {
  createSession,
  findValidSession,
  deleteSession,
  deleteAllUserSessions,
  purgeExpiredSessions,
};

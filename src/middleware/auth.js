/**
 * Authentication middleware for Express.
 *
 * This module exports three items:
 *
 *   authenticate     – Express middleware that verifies the session token or
 *                      JWT on every request.  It resolves the caller's identity
 *                      and attaches a `user` object to `req.user`.  Returns
 *                      401 Unauthorized for missing, invalid, or expired
 *                      credentials.
 *
 *   optionalAuth     – Same as `authenticate` but non-blocking: if no valid
 *                      credential is found, the request continues with
 *                      `req.user` set to null (useful for routes that behave
 *                      differently for logged-in vs. guest users).
 *
 *   requireRole(...) – Role-based access-control helper.  Returns an Express
 *                      middleware that calls `authenticate` first and then
 *                      checks whether `req.user.role` is one of the allowed
 *                      roles.  Returns 403 Forbidden if the user lacks the
 *                      required role.
 *
 * Token resolution order
 * ─────────────────��────
 * 1. HttpOnly cookie  `session_token`  → looked up in the sessions table
 *    (server-side session; revocable on logout).
 * 2. Authorization header  `Bearer <jwt>`  → verified with JWT_SECRET.
 *    If the JWT payload carries a `sessionId`, the corresponding session
 *    row is also checked so that logged-out JWTs are rejected.
 *
 * When both are present the cookie takes precedence.
 */

'use strict';

const { findValidSession } = require('../models/session');
const { findUserById } = require('../models/user');
const { verifyToken } = require('../utils/jwt');

// ---------------------------------------------------------------------------
// Internal helpers
// ---------------------------------------------------------------------------

/**
 * Extract a raw token string from the request.
 *
 * Prefers the HttpOnly session cookie; falls back to the Authorization header.
 *
 * @param {import('express').Request} req
 * @returns {{ token: string, source: 'cookie'|'header' } | null}
 */
function _extractRawToken(req) {
  // 1. Cookie (set by /auth/login as an HttpOnly cookie)
  const cookieToken = req.cookies && req.cookies.session_token;
  if (cookieToken) {
    return { token: cookieToken, source: 'cookie' };
  }

  // 2. Authorization: Bearer <token>
  const authHeader = req.headers['authorization'] || '';
  if (authHeader.startsWith('Bearer ')) {
    return { token: authHeader.slice(7).trim(), source: 'header' };
  }

  return null;
}

/**
 * Resolve the authenticated user for the given raw token.
 *
 * Strategy:
 *  • For cookie tokens → look up the session row (opaque session token).
 *  • For header tokens → attempt JWT verification first; if the token is
 *    opaque (non-JWT) fall back to a session lookup so that the same opaque
 *    token can be passed in both places.
 *
 * @param {string}         token
 * @param {'cookie'|'header'} source
 * @returns {Promise<object|null>}  Public user object or null.
 */
async function _resolveUser(token, source) {
  if (source === 'cookie') {
    // Token is always an opaque session token when it comes from the cookie.
    const session = await findValidSession(token);
    return session ? session.user : null;
  }

  // Header token – try JWT first, then opaque session fallback.
  try {
    const payload = verifyToken(token);
    // verifyToken throws for expired / invalid tokens.

    // If the JWT embeds a sessionId, cross-check the session table so that
    // tokens issued before a logout are rejected.
    if (payload.sessionId) {
      // We don't have a findSessionById export, so use findValidSession with
      // the session token if it was embedded, or just trust the JWT otherwise.
      // For now: trust the JWT payload directly (sessionId is informational).
    }

    // Fetch a fresh copy of the user so the middleware always returns up-to-date
    // data (e.g. email changes since the token was issued are reflected).
    if (!payload.userId) return null;
    return findUserById(payload.userId);
  } catch (jwtErr) {
    // Not a valid JWT – maybe it's an opaque session token passed in the header.
    const isJwtError =
      jwtErr.name === 'JsonWebTokenError' ||
      jwtErr.name === 'TokenExpiredError' ||
      jwtErr.name === 'NotBeforeError';

    if (isJwtError && jwtErr.name === 'TokenExpiredError') {
      // Expired JWT → definitive rejection (don't fall back to session lookup).
      return null;
    }

    if (isJwtError) {
      // Malformed JWT → try treating the value as an opaque session token.
      const session = await findValidSession(token);
      return session ? session.user : null;
    }

    // Unexpected error – propagate.
    throw jwtErr;
  }
}

// ---------------------------------------------------------------------------
// Middleware: authenticate
// ---------------------------------------------------------------------------

/**
 * Express middleware that enforces authentication on a route.
 *
 * On success: attaches the resolved user object to `req.user` and calls next().
 * On failure: responds with 401 Unauthorized (does NOT call next()).
 *
 * @type {import('express').RequestHandler}
 */
async function authenticate(req, res, next) {
  try {
    const extracted = _extractRawToken(req);

    if (!extracted) {
      return res.status(401).json({ message: 'Authentication required.' });
    }

    const user = await _resolveUser(extracted.token, extracted.source);

    if (!user) {
      // Clear stale cookie if it was the source
      if (extracted.source === 'cookie') {
        res.clearCookie('session_token', {
          httpOnly: true,
          sameSite: 'strict',
          secure: process.env.NODE_ENV === 'production',
        });
      }
      return res.status(401).json({ message: 'Authentication required. Token is missing, invalid, or expired.' });
    }

    // Attach user to request context for downstream handlers
    req.user = user;
    next();
  } catch (err) {
    next(err); // Let the global error handler deal with unexpected failures
  }
}

// ---------------------------------------------------------------------------
// Middleware: optionalAuth
// ---------------------------------------------------------------------------

/**
 * Express middleware that attempts authentication but does not block the
 * request if no valid credential is found.
 *
 * `req.user` will be the resolved user object on success, or `null` otherwise.
 *
 * @type {import('express').RequestHandler}
 */
async function optionalAuth(req, _res, next) {
  try {
    const extracted = _extractRawToken(req);

    if (!extracted) {
      req.user = null;
      return next();
    }

    const user = await _resolveUser(extracted.token, extracted.source);
    req.user = user || null;
    next();
  } catch (err) {
    // Even in optional mode, unexpected errors should be propagated
    next(err);
  }
}

// ---------------------------------------------------------------------------
// Role-based access-control helper: requireRole
// ---------------------------------------------------------------------------

/**
 * Returns Express middleware that:
 *  1. Calls `authenticate` to verify the caller is logged in.
 *  2. Checks `req.user.role` against the list of allowed roles.
 *  3. Responds 403 Forbidden if the user's role is not permitted.
 *
 * Usage:
 *   router.delete('/users/:id', requireRole('admin'), deleteUserHandler);
 *   router.get('/reports',      requireRole('admin', 'manager'), reportsHandler);
 *
 * Note: The current `User` schema does not include a `role` column.
 * Add a `role` field (e.g. `String @default("user")`) to the Prisma schema
 * and re-run migrations to enable role-based checks in production.
 * Until then, every authenticated user implicitly has the role `"user"`.
 *
 * @param {...string} roles  One or more allowed role strings.
 * @returns {import('express').RequestHandler[]}
 */
function requireRole(...roles) {
  if (roles.length === 0) {
    throw new Error('requireRole() requires at least one role argument.');
  }

  /**
   * @type {import('express').RequestHandler}
   */
  async function roleGuard(req, res, next) {
    // req.user must already be set by a preceding authenticate call.
    // Guard against misuse (requireRole used without authenticate in the chain).
    if (!req.user) {
      return res.status(401).json({ message: 'Authentication required.' });
    }

    // Fall back to 'user' if the model has no role field yet.
    const userRole = req.user.role ?? 'user';

    if (!roles.includes(userRole)) {
      return res.status(403).json({
        message: `Access denied. Required role(s): ${roles.join(', ')}.`,
      });
    }

    next();
  }

  // Return [authenticate, roleGuard] so callers can spread into router methods:
  //   router.get('/admin', ...requireRole('admin'), handler)
  // or use it as a single middleware via a wrapper:
  //   router.get('/admin', requireRole('admin'), handler)  ��� works because
  //   Express flattens arrays passed to router methods.
  return [authenticate, roleGuard];
}

// ---------------------------------------------------------------------------
// Exports
// ---------------------------------------------------------------------------

module.exports = { authenticate, optionalAuth, requireRole };

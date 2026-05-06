/**
 * Auth controller – business logic for all /auth/* routes.
 *
 * Strategy (hybrid JWT + server-side session):
 *  • A short-lived JWT is issued on login for stateless verification by
 *    downstream services.
 *  • A server-side session row is also persisted so that logout can
 *    immediately invalidate the credential (pure JWTs can't do this).
 *  • The session token is sent as an HttpOnly cookie; the JWT is returned
 *    in the JSON body for clients that prefer the Authorization header.
 */

'use strict';

const { createUser, findUserByEmail, findUserById } = require('../models/user');
const { createSession, findValidSession, deleteSession } = require('../models/session');
const { verifyPassword } = require('../utils/password');
const { signToken } = require('../utils/jwt');

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MIN_PASSWORD_LENGTH = 8;

/**
 * Extract the session token from the request.
 *
 * Looks first in a signed HttpOnly cookie named `session_token`, then in
 * the Authorization header (Bearer scheme).
 *
 * @param {import('express').Request} req
 * @returns {string|null}
 */
function extractToken(req) {
  if (req.cookies && req.cookies.session_token) {
    return req.cookies.session_token;
  }
  const authHeader = req.headers['authorization'] || '';
  if (authHeader.startsWith('Bearer ')) {
    return authHeader.slice(7);
  }
  return null;
}

/**
 * Set the session cookie on the response.
 * @param {import('express').Response} res
 * @param {string} token
 */
function setSessionCookie(res, token) {
  res.cookie('session_token', token, {
    httpOnly: true,
    sameSite: 'strict',
    secure: process.env.NODE_ENV === 'production',
    // 7 days in milliseconds
    maxAge: 7 * 24 * 60 * 60 * 1000,
  });
}

/**
 * Clear the session cookie from the response.
 * @param {import('express').Response} res
 */
function clearSessionCookie(res) {
  res.clearCookie('session_token', {
    httpOnly: true,
    sameSite: 'strict',
    secure: process.env.NODE_ENV === 'production',
  });
}

// ---------------------------------------------------------------------------
// POST /auth/register
// ---------------------------------------------------------------------------

/**
 * Register a new user.
 *
 * Body: { email: string, password: string }
 *
 * Success  201 – { user }
 * Errors   400 – validation failure
 *          409 – email already taken
 */
async function register(req, res) {
  const { email, password } = req.body || {};

  // --- Input validation ---
  const errors = {};

  if (!email || typeof email !== 'string' || !EMAIL_RE.test(email.trim())) {
    errors.email = 'A valid email address is required.';
  }

  if (!password || typeof password !== 'string') {
    errors.password = 'Password is required.';
  } else if (password.length < MIN_PASSWORD_LENGTH) {
    errors.password = `Password must be at least ${MIN_PASSWORD_LENGTH} characters.`;
  }

  if (Object.keys(errors).length > 0) {
    return res.status(400).json({ message: 'Validation failed.', errors });
  }

  // --- Create user ---
  try {
    const user = await createUser({ email: email.trim(), password });
    return res.status(201).json({ user });
  } catch (err) {
    // Prisma unique-constraint violation
    if (err?.code === 'P2002') {
      return res.status(409).json({ message: 'A user with this email already exists.' });
    }
    throw err; // Let global error handler deal with unexpected errors
  }
}

// ---------------------------------------------------------------------------
// POST /auth/login
// ---------------------------------------------------------------------------

/**
 * Log in an existing user.
 *
 * Body: { email: string, password: string }
 *
 * Success  200 – { user, token }   (+ session_token cookie)
 * Errors   400 – missing fields
 *          401 – invalid credentials
 */
async function login(req, res) {
  const { email, password } = req.body || {};

  if (!email || typeof email !== 'string') {
    return res.status(400).json({ message: 'Email is required.' });
  }
  if (!password || typeof password !== 'string') {
    return res.status(400).json({ message: 'Password is required.' });
  }

  // Fetch the user including the hashed password
  const user = await findUserByEmail(email.trim(), { includePassword: true });

  // Use a constant-time-style check: always call verifyPassword even when the
  // user doesn't exist (with a fake hash) to avoid timing-based user enumeration.
  const DUMMY_HASH = '$2b$12$invalidhashplaceholderXXXXXXXXXXXXXXXXXXXXXXXX';
  const isValid = await verifyPassword(password, user?.hashedPassword ?? DUMMY_HASH);

  if (!user || !isValid) {
    return res.status(401).json({ message: 'Invalid email or password.' });
  }

  // Create server-side session
  const session = await createSession(user.id);

  // Also issue a JWT (stateless shortcut for the middleware / external services)
  const token = signToken({ userId: user.id, email: user.email });

  setSessionCookie(res, session.token);

  // Strip the hashedPassword from the returned user object
  const { hashedPassword: _omit, ...publicUser } = user;

  return res.status(200).json({ user: publicUser, token });
}

// ---------------------------------------------------------------------------
// POST /auth/logout
// ---------------------------------------------------------------------------

/**
 * Log out the current user by invalidating their session.
 *
 * Reads the session token from the cookie (or Authorization header).
 *
 * Success  200 – { message }
 * Errors   401 – no active session found
 */
async function logout(req, res) {
  const token = extractToken(req);

  if (!token) {
    return res.status(401).json({ message: 'No active session.' });
  }

  const deleted = await deleteSession(token);

  clearSessionCookie(res);

  if (!deleted) {
    // Session was already gone – still considered a successful logout
    return res.status(200).json({ message: 'Logged out.' });
  }

  return res.status(200).json({ message: 'Logged out.' });
}

// ---------------------------------------------------------------------------
// GET /auth/me
// ---------------------------------------------------------------------------

/**
 * Return the currently authenticated user.
 *
 * Reads the session token from the cookie (or Authorization header).
 *
 * Success  200 – { user }
 * Errors   401 – missing or invalid/expired token
 */
async function me(req, res) {
  const token = extractToken(req);

  if (!token) {
    return res.status(401).json({ message: 'Authentication required.' });
  }

  const session = await findValidSession(token);

  if (!session) {
    clearSessionCookie(res);
    return res.status(401).json({ message: 'Session expired or invalid.' });
  }

  return res.status(200).json({ user: session.user });
}

module.exports = { register, login, logout, me };

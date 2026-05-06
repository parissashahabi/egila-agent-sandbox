/**
 * Express application entry point.
 *
 * Sets up middleware, mounts routers, and starts the HTTP server.
 *
 * Route visibility:
 *   Public  – accessible without authentication.
 *   Private – protected by the `authenticate` middleware; returns 401 if the
 *             caller is not logged in.
 */

'use strict';

require('dotenv').config();

const express = require('express');
const authRouter = require('./routes/auth');
const { authenticate } = require('./middleware/auth');

const app = express();

// ---------------------------------------------------------------------------
// Middleware
// ---------------------------------------------------------------------------

// Parse JSON request bodies
app.use(express.json());

// Parse URL-encoded request bodies (forms)
app.use(express.urlencoded({ extended: true }));

// Parse cookies (needed for session_token HttpOnly cookie)
// Use a lightweight inline parser so we don't introduce a new dependency.
// For production use you may want to install the `cookie-parser` package
// and replace this with:  app.use(require('cookie-parser')());
app.use((req, _res, next) => {
  req.cookies = {};
  const cookieHeader = req.headers['cookie'] || '';
  cookieHeader.split(';').forEach((pair) => {
    const idx = pair.indexOf('=');
    if (idx === -1) return;
    const key = pair.slice(0, idx).trim();
    const val = decodeURIComponent(pair.slice(idx + 1).trim());
    req.cookies[key] = val;
  });
  next();
});

// ---------------------------------------------------------------------------
// Routes
// ---------------------------------------------------------------------------

// --- Public routes ---

// Auth endpoints (/auth/register and /auth/login are public; /auth/me and
// /auth/logout are protected internally by the auth router).
app.use('/auth', authRouter);

// Health-check (public – no authentication needed)
app.get('/health', (_req, res) => res.json({ status: 'ok' }));

// ---------------------------------------------------------------------------
// Private routes
//
// Apply `authenticate` to any router/prefix that should be accessible only
// to logged-in users.  Two patterns are shown below:
//
//   Pattern A – protect an entire prefix with a single app.use() call:
//     app.use('/api', authenticate, apiRouter);
//
//   Pattern B – protect individual routes inline (used in src/routes/auth.js
//     for /auth/me and /auth/logout).
//
// The example below uses Pattern A for a hypothetical /api prefix.
// Remove or replace it with your actual private routers.
// ---------------------------------------------------------------------------

// Example: protect all /api/* routes (uncomment when you add an api router)
// const apiRouter = require('./routes/api');
// app.use('/api', authenticate, apiRouter);

// ---------------------------------------------------------------------------
// Error handling
// ---------------------------------------------------------------------------

// 404 catch-all
app.use((_req, res) => {
  res.status(404).json({ message: 'Not found.' });
});

// Global error handler
// eslint-disable-next-line no-unused-vars
app.use((err, _req, res, _next) => {
  console.error(err);
  res.status(500).json({ message: 'Internal server error.' });
});

// ---------------------------------------------------------------------------
// Start
// ---------------------------------------------------------------------------

const PORT = process.env.PORT || 3000;

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`Auth server listening on http://localhost:${PORT}`);
  });
}

module.exports = app; // exported for testing

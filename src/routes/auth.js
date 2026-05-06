/**
 * Auth router – mounts all /auth/* endpoints.
 *
 * Routes:
 *   POST /auth/register  – create a new account             (public)
 *   POST /auth/login     – authenticate and issue a session / JWT (public)
 *   POST /auth/logout    – invalidate the current session   (protected)
 *   GET  /auth/me        – return the currently authenticated user (protected)
 */

'use strict';

const { Router } = require('express');
const { register, login, logout, me } = require('../controllers/auth');
const { authenticate } = require('../middleware/auth');

const router = Router();

// Public routes – no authentication required
router.post('/register', register);
router.post('/login', login);

// Protected routes – require a valid session/token
router.post('/logout', authenticate, logout);
router.get('/me', authenticate, me);

module.exports = router;

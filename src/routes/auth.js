/**
 * Auth router – mounts all /auth/* endpoints.
 *
 * Routes:
 *   POST /auth/register  – create a new account
 *   POST /auth/login     – authenticate and issue a session / JWT
 *   POST /auth/logout    – invalidate the current session
 *   GET  /auth/me        – return the currently authenticated user
 */

'use strict';

const { Router } = require('express');
const { register, login, logout, me } = require('../controllers/auth');

const router = Router();

router.post('/register', register);
router.post('/login', login);
router.post('/logout', logout);
router.get('/me', me);

module.exports = router;

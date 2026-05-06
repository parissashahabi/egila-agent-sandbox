/**
 * User model – thin wrapper around the Prisma `User` table.
 *
 * All methods operate on the canonical `users` table defined in
 * prisma/schema.prisma and apply the project's password-hashing policy via
 * src/utils/password.js.
 *
 * Returned user objects never include the `hashedPassword` field unless the
 * caller explicitly opts in (opt-in avoids accidental exposure in API
 * responses).
 */

'use strict';

const prisma = require('../db/client');
const { hashPassword } = require('../utils/password');

// Fields that are safe to return to API consumers
const PUBLIC_SELECT = {
  id: true,
  email: true,
  createdAt: true,
  updatedAt: true,
};

/**
 * Create a new user.
 *
 * @param {object} params
 * @param {string} params.email       User's email address (unique).
 * @param {string} params.password    Plain-text password (will be hashed).
 * @returns {Promise<object>}         The created user (public fields only).
 * @throws Will throw if the email is already registered (Prisma P2002).
 */
async function createUser({ email, password }) {
  const normalizedEmail = email.trim().toLowerCase();
  const hashedPassword = await hashPassword(password);

  return prisma.user.create({
    data: {
      email: normalizedEmail,
      hashedPassword,
    },
    select: PUBLIC_SELECT,
  });
}

/**
 * Find a user by their email address.
 *
 * @param {string} email
 * @param {object} [options]
 * @param {boolean} [options.includePassword=false]
 *   When true, the `hashedPassword` field is included in the result.
 *   Use this ONLY inside authentication logic, never in API responses.
 * @returns {Promise<object|null>}
 */
async function findUserByEmail(email, { includePassword = false } = {}) {
  const normalizedEmail = email.trim().toLowerCase();
  const select = includePassword
    ? { ...PUBLIC_SELECT, hashedPassword: true }
    : PUBLIC_SELECT;

  return prisma.user.findUnique({
    where: { email: normalizedEmail },
    select,
  });
}

/**
 * Find a user by their primary key.
 *
 * @param {string} id
 * @param {object} [options]
 * @param {boolean} [options.includePassword=false]
 * @returns {Promise<object|null>}
 */
async function findUserById(id, { includePassword = false } = {}) {
  const select = includePassword
    ? { ...PUBLIC_SELECT, hashedPassword: true }
    : PUBLIC_SELECT;

  return prisma.user.findUnique({
    where: { id },
    select,
  });
}

/**
 * Update a user's mutable fields.
 *
 * @param {string} id
 * @param {object} data   Fields to update (e.g. { email } or { password }).
 *                        If `data.password` is present it will be hashed
 *                        before being stored.
 * @returns {Promise<object>}  Updated user (public fields only).
 */
async function updateUser(id, data) {
  const payload = { ...data };

  if (payload.email) {
    payload.email = payload.email.trim().toLowerCase();
  }

  if (payload.password) {
    payload.hashedPassword = await hashPassword(payload.password);
    delete payload.password;
  }

  return prisma.user.update({
    where: { id },
    data: payload,
    select: PUBLIC_SELECT,
  });
}

/**
 * Delete a user and cascade-delete their sessions.
 *
 * @param {string} id
 * @returns {Promise<object>}  The deleted user record (public fields only).
 */
async function deleteUser(id) {
  return prisma.user.delete({
    where: { id },
    select: PUBLIC_SELECT,
  });
}

module.exports = {
  createUser,
  findUserByEmail,
  findUserById,
  updateUser,
  deleteUser,
};

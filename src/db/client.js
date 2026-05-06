/**
 * Singleton Prisma client instance.
 *
 * Importing this module anywhere in the app gives you the same connected
 * client, which avoids hitting SQLite's connection limit in development
 * and prevents "too many clients" errors in production.
 */

'use strict';

const { PrismaClient } = require('../../generated/prisma');

let prisma;

if (process.env.NODE_ENV === 'production') {
  prisma = new PrismaClient();
} else {
  // Reuse the client across hot-reloads in development
  if (!global.__prisma) {
    global.__prisma = new PrismaClient({
      log: ['query', 'info', 'warn', 'error'],
    });
  }
  prisma = global.__prisma;
}

module.exports = prisma;

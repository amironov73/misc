#!/usr/bin/env node
'use strict';

/**
 * Минимальный статический сервер для локального запуска каталога.
 * Не требует зависимостей: используется только стандартная библиотека Node.js.
 *
 * Запуск:  node server.js  (или npm start)
 * Порт:    переменная окружения PORT (по умолчанию 5173)
 * Хост:    переменная окружения HOST (по умолчанию 127.0.0.1)
 */

const http = require('http');
const fs = require('fs');
const path = require('path');
const { URL } = require('url');
const { execFile } = require('node:child_process');

const ROOT = __dirname;
const PORT = Number(process.env.PORT) || 5173;
const HOST = process.env.HOST || '127.0.0.1';

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.htm': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
  '.otf': 'font/otf',
  '.txt': 'text/plain; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8'
};

function sendError(res, status, message) {
  const body = '<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>' +
    status + '</title></head><body style="font-family:system-ui;padding:40px"><h1>' +
    status + '</h1><p>' + message + '</p></body></html>';
  res.writeHead(status, {
    'Content-Type': 'text/html; charset=utf-8',
    'Content-Length': Buffer.byteLength(body),
    'Cache-Control': 'no-store'
  });
  res.end(body);
}

function resolveFile(urlPath) {
  let decoded;
  try {
    decoded = decodeURIComponent(urlPath);
  } catch (error) {
    return null;
  }
  const normalized = path.posix.normalize(decoded).replace(/^\/+/, '');
  const target = path.resolve(ROOT, normalized || 'index.html');
  const rootWithSep = ROOT.endsWith(path.sep) ? ROOT : ROOT + path.sep;
  if (target !== ROOT && !target.startsWith(rootWithSep)) return null;
  return target;
}

function openBrowser(url) {
  if (process.platform === 'win32') {
    execFile('rundll32', ['url.dll,FileProtocolHandler', url]);
  } else if (process.platform === 'darwin') {
    execFile('open', [url]);
  } else {
    execFile('xdg-open', [url]);
  }
}

const server = http.createServer(function (req, res) {
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    res.writeHead(405, { Allow: 'GET, HEAD', 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Method Not Allowed');
    return;
  }

  let parsedUrl;
  try {
    parsedUrl = new URL(req.url, 'http://localhost');
  } catch (error) {
    sendError(res, 400, 'Некорректный адрес запроса.');
    return;
  }

  let filePath = resolveFile(parsedUrl.pathname);
  if (!filePath) {
    sendError(res, 403, 'Доступ запрещён.');
    return;
  }

  fs.stat(filePath, function (statError, stats) {
    if (!statError && stats.isDirectory()) {
      filePath = path.join(filePath, 'index.html');
    }
    fs.readFile(filePath, function (readError, content) {
      if (readError) {
        if (readError.code === 'ENOENT' || readError.code === 'EISDIR') {
          sendError(res, 404, 'Страница не найдена. <a href="/">На главную</a>');
        } else {
          sendError(res, 500, 'Не удалось прочитать файл.');
        }
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      const type = MIME_TYPES[ext] || 'application/octet-stream';
      res.writeHead(200, {
        'Content-Type': type,
        'Content-Length': content.length,
        'Cache-Control': 'no-cache',
        'X-Content-Type-Options': 'nosniff'
      });
      if (req.method === 'HEAD') {
        res.end();
      } else {
        res.end(content);
      }
    });
  });
});

server.listen(PORT, HOST, function () {
  const url = 'http://' + HOST + ':' + PORT + '/';
  openBrowser(url);
  console.log('Электронный каталог НТБ ИРНИТУ запущен:' + url);
  console.log('Для остановки нажмите Ctrl+C.');
});

server.on('error', function (error) {
  if (error && error.code === 'EADDRINUSE') {
    console.error('Порт ' + PORT + ' уже занят. Задайте другой порт: PORT=8080 npm start');
  } else {
    console.error('Ошибка сервера:', error.message);
  }
  process.exit(1);
});

// Запуск: npm run audit:ui — аудит верстки (див. tests/e2e/audit.cjs). Результат: shots/audit/index.html
// Потрібні Java (емулятор) і Chromium для Playwright (локально: CHROME_PATH=/шлях/до/chromium).
const { spawnSync } = require('child_process')
const path = require('path'), fs = require('fs')
const root = path.join(__dirname, '../..')
const env = { ...process.env,
  VITE_FIREBASE_DATABASE_URL: 'http://127.0.0.1:9000/?ns=demo-e2e-default-rtdb',
  VITE_FIREBASE_PROJECT_ID: 'demo-e2e', VITE_FIREBASE_API_KEY: 'fake-api-key' }
// Правила БД — копія з webid4. Якщо поруч лежить webid4 і копія застаріла — попереджаємо.
const adminRules = path.join(root, '../webid4/database.rules.json')
if (fs.existsSync(adminRules) && fs.readFileSync(adminRules, 'utf8') !== fs.readFileSync(path.join(__dirname, 'database.rules.json'), 'utf8'))
  console.warn('⚠ tests/e2e/database.rules.json відрізняється від webid4/database.rules.json — оновіть копію')
const run = (cmd, args) => { const r = spawnSync(cmd, args, { cwd: root, env, stdio: 'inherit' }); if (r.status !== 0) process.exit(r.status || 1) }
run('npx', ['vite', 'build', '--outDir', 'dist-e2e', '--emptyOutDir'])
run('npx', ['--yes', 'firebase-tools@13', 'emulators:exec', '--config', 'tests/e2e/firebase.json',
  '--only', 'database', '--project', 'demo-e2e', 'node tests/e2e/audit.cjs'])

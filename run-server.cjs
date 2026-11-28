const { spawnSync } = require('node:child_process');

const candidates = process.platform === 'win32'
  ? [['python'], ['py', '-3']]
  : [['python3'], ['python']];

for (const [command, ...options] of candidates) {
  const result = spawnSync(command, [...options, 'server/run.py', ...process.argv.slice(2)], { stdio: 'inherit' });
  if (result.error?.code === 'ENOENT') continue;
  if (result.error) throw result.error;
  process.exitCode = result.status ?? 1;
  return;
}

console.error('Python 3 was not found. Install Python and make it available on PATH.');
process.exitCode = 1;

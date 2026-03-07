import { exec } from 'node:child_process';

export function run(command) {
  return new Promise((resolve) => {
    exec(command, { maxBuffer: 4 * 1024 * 1024 }, (error, stdout, stderr) => {
      resolve({ ok: !error, stdout: stdout?.trim() || '', stderr: stderr?.trim() || '', error: error?.message || null });
    });
  });
}

export function safeJson(text) {
  try { return JSON.parse(text); } catch { return null; }
}

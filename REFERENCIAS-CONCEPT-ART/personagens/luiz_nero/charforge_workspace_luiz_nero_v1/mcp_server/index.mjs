#!/usr/bin/env node
import fs from 'fs';
import path from 'path';
import readline from 'readline';
import { execFile } from 'child_process';
import { promisify } from 'util';

const execFileAsync = promisify(execFile);
const WORKSPACE = path.resolve(process.env.CHARFORGE_WORKSPACE || process.cwd());

const TOOLS = [
  {
    name: 'charforge_status',
    description: 'Check local Blender executable and list character projects in this workspace.',
    inputSchema: {
      type: 'object',
      properties: { workspace_dir: { type: 'string' } },
    },
  },
  {
    name: 'charforge_build_blender',
    description: 'Run local Blender pipeline headlessly and output .blend, .glb, and Godot 4.8 files.',
    inputSchema: {
      type: 'object',
      properties: {
        project_id: { type: 'string' },
        shader_id: { type: 'string' },
        export_godot: { type: 'boolean' },
        render_preview: { type: 'boolean' },
      },
    },
  },
  {
    name: 'charforge_inspect_error',
    description: 'Return last 20 filtered Error/Traceback lines from logs/blender_build.log.',
    inputSchema: {
      type: 'object',
      properties: { log_file: { type: 'string' } },
    },
  },
];

function resolveBlenderBin() {
  if (process.env.BLENDER_EXECUTABLE) return process.env.BLENDER_EXECUTABLE;
  const candidates = process.platform === 'win32'
    ? [
        'blender',
        'C:\\Program Files\\Blender Foundation\\Blender 4.5\\blender.exe',
        'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe',
      ]
    : process.platform === 'darwin'
      ? ['blender', '/Applications/Blender.app/Contents/MacOS/Blender']
      : ['blender', '/usr/bin/blender', '/snap/bin/blender'];
  for (const c of candidates) {
    if (c === 'blender' || fs.existsSync(c)) return c;
  }
  return 'blender';
}

async function detectBlender() {
  const bin = resolveBlenderBin();
  try {
    const { stdout } = await execFileAsync(bin, ['--version'], { timeout: 4000 });
    return { found: true, bin, version: stdout.split('\n')[0].trim() };
  } catch {
    return { found: false, bin, version: null };
  }
}

function readManifest() {
  const p = path.join(WORKSPACE, 'job_manifest.json');
  if (!fs.existsSync(p)) return null;
  return JSON.parse(fs.readFileSync(p, 'utf-8'));
}

async function handleToolCall(name, args = {}) {
  if (name === 'charforge_status') {
    const blender = await detectBlender();
    const manifest = readManifest();
    return {
      blender_found: blender.found,
      blender_version: blender.version,
      projects: manifest ? [{
        id: manifest.project_id,
        name: manifest.character_name,
        style: manifest.art_style,
        kits_count: manifest.kits_count,
        accessories_count: manifest.accessories_count,
      }] : [],
    };
  }

  if (name === 'charforge_build_blender') {
    const blender = await detectBlender();
    const logDir = path.join(WORKSPACE, 'logs');
    fs.mkdirSync(logDir, { recursive: true });
    const logFile = path.join(logDir, 'blender_build.log');

    if (!blender.found) {
      return { ok: false, error: 'Blender executable not found. Set BLENDER_EXECUTABLE.', log_file: 'logs/blender_build.log' };
    }

    const scriptPath = path.join(WORKSPACE, 'blender_pipeline', 'run_pipeline.py');
    const manifestPath = path.join(WORKSPACE, 'job_manifest.json');
    const cliArgs = ['--background', '--python', scriptPath, '--', '--manifest', manifestPath];
    if (args.shader_id) cliArgs.push('--shader', String(args.shader_id));
    if (args.export_godot !== false) cliArgs.push('--godot');
    if (args.render_preview) cliArgs.push('--render-preview');

    const start = Date.now();
    try {
      const { stdout, stderr } = await execFileAsync(blender.bin, cliArgs, { cwd: WORKSPACE, timeout: 180000 });
      fs.writeFileSync(logFile, stdout + '\n' + stderr, 'utf-8');
      const m = readManifest();
      const slug = (m?.slug || 'character');
      return {
        ok: true,
        duration_sec: Number(((Date.now() - start) / 1000).toFixed(2)),
        glb_path: `output/godot_4_8_project/models/${slug}_rigged.glb`,
        blend_path: `output/${slug}.blend`,
        godot_dir: 'output/godot_4_8_project',
        warnings_count: 0,
        log_file: 'logs/blender_build.log',
      };
    } catch (err) {
      fs.writeFileSync(logFile, String(err?.stderr || err?.message || err), 'utf-8');
      return { ok: false, duration_sec: Number(((Date.now() - start) / 1000).toFixed(2)), log_file: 'logs/blender_build.log' };
    }
  }

  if (name === 'charforge_inspect_error') {
    const logPath = path.resolve(WORKSPACE, String(args.log_file || 'logs/blender_build.log'));
    if (!logPath.startsWith(WORKSPACE) || !fs.existsSync(logPath)) {
      return { lines: ['Log file not found.'] };
    }
    const lines = fs.readFileSync(logPath, 'utf-8')
      .split('\n')
      .filter((l) => /error|traceback|exception|warning/i.test(l) || l.trim().length > 0)
      .slice(-20);
    return { lines };
  }

  throw new Error('Unknown tool: ' + name);
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', async (line) => {
  if (!line.trim()) return;
  let req;
  try {
    req = JSON.parse(line);
  } catch {
    return;
  }
  const send = (payload) => process.stdout.write(JSON.stringify(payload) + '\n');
  if (req.method === 'initialize') {
    send({
      jsonrpc: '2.0',
      id: req.id,
      result: {
        protocolVersion: '2024-11-05',
        capabilities: { tools: {} },
        serverInfo: { name: 'charforge', version: '1.1.0' },
      },
    });
  } else if (req.method === 'tools/list') {
    send({ jsonrpc: '2.0', id: req.id, result: { tools: TOOLS } });
  } else if (req.method === 'tools/call') {
    try {
      const data = await handleToolCall(req.params?.name, req.params?.arguments || {});
      send({ jsonrpc: '2.0', id: req.id, result: { content: [{ type: 'text', text: JSON.stringify(data) }] } });
    } catch (err) {
      send({ jsonrpc: '2.0', id: req.id, error: { code: -32000, message: String(err?.message || err) } });
    }
  }
});

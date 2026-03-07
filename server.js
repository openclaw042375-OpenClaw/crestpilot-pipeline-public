const http = require('http');
const fs = require('fs').promises;
const path = require('path');
const url = require('url');

const PORT = 8899;
const DATA_FILE = path.join(__dirname, 'mc-data.json');
const ACTIVITY_FILE = path.join(__dirname, 'mc-activity.json');
const INDEX_FILE = path.join(__dirname, 'index.html');

const server = http.createServer(async (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    res.writeHead(200);
    res.end();
    return;
  }

  const parsedUrl = url.parse(req.url, true);
  const pathname = parsedUrl.pathname;

  try {
    if (pathname === '/') {
      // Serve index.html with explicit HTML MIME
      const html = await fs.readFile(INDEX_FILE, 'utf8');
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(html);
      return;
    }

    if (pathname === '/mc/status') {
      const uptime = process.uptime();
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({
        status: 'online',
        uptime: `${Math.floor(uptime / 3600)}h ${Math.floor((uptime % 3600) / 60)}m`,
        lastRefresh: new Date().toISOString(),
        timestamp: Date.now()
      }));
      return;
    }

    if (pathname === '/mc/data') {
      if (req.method === 'GET') {
        let data = {};
        try {
          const content = await fs.readFile(DATA_FILE, 'utf8');
          data = JSON.parse(content);
        } catch {}
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(data));
        return;
      }
      if (req.method === 'POST') {
        let body = '';
        req.on('data', chunk => body += chunk);
        req.on('end', async () => {
          try {
            const data = JSON.parse(body);
            await fs.writeFile(DATA_FILE, JSON.stringify(data, null, 2), 'utf8');
            res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
            res.end(JSON.stringify({ success: true }));
          } catch (err) {
            res.writeHead(500);
            res.end(JSON.stringify({ error: 'Parse failed' }));
          }
        });
        return;
      }
    }

    if (pathname === '/mc/weather') {
      const city = parsedUrl.query.city || 'San Francisco';
      try {
        const fetch = (await import('node-fetch')).default;
        const response = await fetch(`https://wttr.in/${encodeURIComponent(city)}?format=j1`);
        const data = await response.json();
        const current = data.current_condition[0];
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({
          city: data.nearest_area[0].areaName[0].value,
          temperature: current.temp_C,
          condition: current.weatherDesc[0].value,
          feels_like: current.feelsLikeC
        }));
      } catch (err) {
        res.writeHead(500);
        res.end(JSON.stringify({ error: 'Weather fetch failed' }));
      }
      return;
    }

    if (pathname === '/mc/activity') {
      if (req.method === 'GET') {
        let activities = [];
        try {
          const content = await fs.readFile(ACTIVITY_FILE, 'utf8');
          activities = JSON.parse(content);
        } catch {}
        res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify(activities.slice(-50)));
        return;
      }
      if (req.method === 'POST') {
        let body = '';
        req.on('data', chunk => body += chunk);
        req.on('end', async () => {
          try {
            let activities = [];
            try {
              const content = await fs.readFile(ACTIVITY_FILE, 'utf8');
              activities = JSON.parse(content);
            } catch {}
            activities.unshift({
              ...JSON.parse(body),
              timestamp: new Date().toISOString(),
              id: Date.now()
            });
            await fs.writeFile(ACTIVITY_FILE, JSON.stringify(activities.slice(0, 1000), null, 2), 'utf8');
            res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
            res.end(JSON.stringify({ success: true }));
          } catch (err) {
            res.writeHead(500);
            res.end(JSON.stringify({ error: 'Write failed' }));
          }
        });
        return;
      }
    }

    res.writeHead(404);
    res.end('Not Found');
  } catch (err) {
    res.writeHead(500);
    res.end('Server Error');
  }
});

server.listen(PORT, () => {
  console.log(`Mission Control Server running at http://localhost:${PORT}`);
});

// /mc/projects: Parse PROJECTS.md
if (pathname === '/mc/projects') {
  try {
    const projectsContent = await fs.readFile(path.join(__dirname, 'PROJECTS.md'), 'utf8');
    const lines = projectsContent.split('\\n');
    const projects = [];
    let currentProject = null;
    for (let line of lines) {
      if (line.startsWith('## ')) {
        if (currentProject) projects.push(currentProject);
        currentProject = { title: line.slice(3), status: '', artifacts: '', details: [] };
      } else if (currentProject && (line.includes('**Status:**') || line.includes('**Artifacts:**') || line.includes('**Goal:**'))) {
        currentProject.status = line;
      } else if (currentProject) {
        currentProject.details.push(line.trim());
      }
    }
    if (currentProject) projects.push(currentProject);
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ projects }));
  } catch (err) {
    res.writeHead(500);
    res.end(JSON.stringify({ error: 'PROJECTS.md parse failed' }));
  }
  return;
}

// /mc/skills: List available skills
if (pathname === '/mc/skills') {
  try {
    const skillsDir = '/usr/local/lib/node_modules/openclaw/skills';
    const fs = require('fs');
    const skills = fs.readdirSync(skillsDir).filter(f => fs.statSync(`${skillsDir}/${f}`).isDirectory()).map(f => ({
      name: f,
      path: `${skillsDir}/${f}/SKILL.md`
    }));
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ skills }));
  } catch (err) {
    res.writeHead(500);
    res.end(JSON.stringify({ error: 'Skills list failed' }));
  }
  return;
}

// Init data files
(async () => {
  try {
    await fs.access(DATA_FILE);
  } catch {
    await fs.writeFile(DATA_FILE, '{}');
  }
  try {
    await fs.access(ACTIVITY_FILE);
  } catch {
    await fs.writeFile(ACTIVITY_FILE, '[]');
  }
})();
Add PROJECTS.md endpoint

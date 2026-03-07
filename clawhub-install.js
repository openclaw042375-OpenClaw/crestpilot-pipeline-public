const https = require('https');
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const SKILLS_DIR = '/Users/openclaw/.openclaw/workspace/skills';

function installSkill(skillName) {
  const url = `https://clawhub.com/api/skills/${skillName}?format=zip`;
  console.log(`Fetching ${skillName} from ClawHub...`);
  // Fetch ZIP, extract to SKILLS_DIR/skillName/
  // Placeholder: manual download recommended for now
  console.log(`Manual: https://clawhub.com/skills/${skillName}`);
  console.log(`Download ZIP → extract to ${SKILLS_DIR}/${skillName}/`);
  console.log('Run: read ${SKILLS_DIR}/${skillName}/SKILL.md → auto-applies');
}

const [, , skill] = process.argv;
if (skill) installSkill(skill);
else console.log('Usage: node clawhub-install.js <skill-name>');

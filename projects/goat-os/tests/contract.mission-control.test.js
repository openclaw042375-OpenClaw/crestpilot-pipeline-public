import fs from 'node:fs';
import path from 'node:path';
import Ajv from 'ajv';
import addFormats from 'ajv-formats';
import { buildMissionControlResponse } from '../core/mission-control.js';

async function main() {
  const schemaPath = path.resolve('shared/contracts/mission-control.schema.json');
  const schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));

  const ajv = new Ajv({ allErrors: true, strict: false });
  addFormats(ajv);
  const validate = ajv.compile(schema);

  const payload = await buildMissionControlResponse();
  const ok = validate(payload);

  if (!ok) {
    console.error('❌ mission-control contract validation failed');
    console.error(JSON.stringify(validate.errors, null, 2));
    process.exit(1);
  }

  console.log('✅ mission-control contract validation passed');
}

main().catch((e) => {
  console.error('❌ test crashed', e);
  process.exit(1);
});

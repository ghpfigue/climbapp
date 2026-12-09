import { execFileSync } from 'node:child_process'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import openapiTS, { astToString } from 'openapi-typescript'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const REPO_ROOT = resolve(ROOT, '..')
const BACKEND_DIR = resolve(REPO_ROOT, 'backend')
const DEFAULT_SCHEMA_PATH = resolve(BACKEND_DIR, 'openapi.json')
const DEFAULT_OUTPUT_PATH = resolve(ROOT, 'src/api/schema.ts')

export const GENERATED_HEADER = `/**
 * This file was auto-generated from backend/openapi.json.
 * Do not make direct changes to the file.
 * Run \`npm run generate:api\` to regenerate.
 */

`

export async function renderSchemaTypes(schemaObject) {
  const ast = await openapiTS(schemaObject)
  return `${GENERATED_HEADER}${astToString(ast)}`
}

export async function verifyGeneratedClient({
  schemaPath = DEFAULT_SCHEMA_PATH,
  outputPath = DEFAULT_OUTPUT_PATH,
} = {}) {
  const schemaContent = readExistingFile(schemaPath)
  if (schemaContent === null) {
    return {
      ok: false,
      errors: [`Missing schema file at ${schemaPath}`],
    }
  }

  const expectedTypes = await renderSchemaTypes(JSON.parse(schemaContent))
  const currentTypes = readExistingFile(outputPath)

  if (currentTypes !== expectedTypes) {
    return {
      ok: false,
      errors: ['frontend/src/api/schema.ts is out of date with backend/openapi.json.'],
    }
  }

  return { ok: true, errors: [] }
}

function parseArgValue(flag) {
  const index = process.argv.indexOf(flag)
  if (index !== -1 && index + 1 < process.argv.length) {
    return resolve(process.cwd(), process.argv[index + 1])
  }
  return null
}

const SCHEMA_PATH = parseArgValue('--schema') ?? DEFAULT_SCHEMA_PATH
const GENERATED_SCHEMA_TS_PATH = parseArgValue('--output') ?? DEFAULT_OUTPUT_PATH

const checkMode = process.argv.includes('--check')
const fromSchemaOnly = process.argv.includes('--from-schema') || Boolean(parseArgValue('--schema'))

function exportBackendSchema() {
  const output = execFileSync(
    'uv',
    ['run', '--locked', 'python', 'manage.py', 'spectacular', '--format', 'openapi-json', '--validate'],
    {
      cwd: BACKEND_DIR,
      env: {
        ...process.env,
        DJANGO_SETTINGS_MODULE: process.env.DJANGO_SETTINGS_MODULE || 'config.settings.test',
      },
      encoding: 'utf-8',
      stdio: ['ignore', 'pipe', 'pipe'],
    },
  )

  const parsed = JSON.parse(output)
  return `${JSON.stringify(parsed, null, 2)}\n`
}

function readExistingFile(filePath) {
  try {
    return readFileSync(filePath, 'utf-8')
  } catch {
    return null
  }
}

async function main() {
  let schemaJson
  if (fromSchemaOnly) {
    const existing = readExistingFile(SCHEMA_PATH)
    if (existing === null) {
      throw new Error(`Missing schema file at ${SCHEMA_PATH}`)
    }
    schemaJson = `${JSON.stringify(JSON.parse(existing), null, 2)}\n`
  } else {
    schemaJson = exportBackendSchema()
  }

  const schemaObject = JSON.parse(schemaJson)
  const ast = await openapiTS(schemaObject)
  const schemaTs = `${GENERATED_HEADER}${astToString(ast)}`

  if (checkMode) {
    const mismatches = []
    if (!fromSchemaOnly) {
      const currentSchemaJson = readExistingFile(SCHEMA_PATH)
      if (currentSchemaJson !== schemaJson) {
        mismatches.push('backend/openapi.json is out of date with the Django OpenAPI schema.')
      }
    }

    const currentSchemaTs = readExistingFile(GENERATED_SCHEMA_TS_PATH)
    if (currentSchemaTs !== schemaTs) {
      mismatches.push('frontend/src/api/schema.ts is out of date with backend/openapi.json.')
    }

    if (mismatches.length > 0) {
      for (const message of mismatches) {
        console.error(message)
      }
      console.error('Run `npm run generate:api` in frontend/ to update the generated API client.')
      process.exit(1)
    }

    console.log('OpenAPI schema and generated TypeScript client are up to date.')
    return
  }

  if (!fromSchemaOnly) {
    writeFileSync(SCHEMA_PATH, schemaJson, 'utf-8')
    console.log('written ../backend/openapi.json')
  }

  mkdirSync(dirname(GENERATED_SCHEMA_TS_PATH), { recursive: true })
  writeFileSync(GENERATED_SCHEMA_TS_PATH, schemaTs, 'utf-8')
  console.log('written src/api/schema.ts')
}

const currentFilePath = fileURLToPath(import.meta.url)
if (process.argv[1] && resolve(process.argv[1]) === currentFilePath) {
  main().catch((error) => {
    console.error(error instanceof Error ? error.message : error)
    process.exit(1)
  })
}

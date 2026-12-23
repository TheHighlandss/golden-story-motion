#!/usr/bin/env node
const fs = require('node:fs')
const path = require('node:path')
const [destination, option, ...extra] = process.argv.slice(2)
if (!destination || destination.startsWith('-') || extra.length || (option !== undefined && option !== '--cinematic')) {
  console.error('Usage: node scripts/new.cjs <new-project-directory> [--cinematic]')
  process.exit(2)
}
const dir = path.resolve(destination)
const template = path.resolve(__dirname, '../assets/starter')
if (fs.existsSync(dir)) {
  console.error('Destination already exists. Pick a new path or edit the existing project.')
  process.exit(1)
}
fs.mkdirSync(path.dirname(dir), {recursive: true})
fs.mkdirSync(dir)
fs.cpSync(template, dir, {recursive: true, force: false, errorOnExist: true})
if (option === '--cinematic') {
  const effects = path.resolve(__dirname, '../assets/cinematic')
  fs.cpSync(effects, dir, {recursive: true, force: false, errorOnExist: true})
  console.log('Added materials.js, world.js and impact.js. Import the functions you need in story.js.')
}
console.log('Created', dir)
console.log('Edit episode.json, then run node render.cjs proof proof-v1 in that folder.')

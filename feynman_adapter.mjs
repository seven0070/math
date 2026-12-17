// Calls Companion's own packaged modules. This offline path makes no API requests.
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {buildProjectAgentsTemplate,buildSessionLogsReadme} from './vendor/feynman/extensions/research-tools/project-scaffold.ts';
import {extractPaperSections} from './vendor/feynman/extensions/research-tools/alpha-sections.ts';
import {readPromptSpecs} from './vendor/feynman/metadata/commands.mjs';
const root=fileURLToPath(new URL('./vendor/feynman/',import.meta.url));
const doc=JSON.parse(readFileSync(0,'utf8'));
const sections=extractPaperSections(doc.text,undefined,['abstract','methods','results','limitations','conclusion']);
const workflows=readPromptSpecs(root).filter(x=>x.topLevelCli);
process.stdout.write(JSON.stringify({sections,workflows,guide:buildProjectAgentsTemplate(),session:buildSessionLogsReadme()}));

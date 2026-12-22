#!/usr/bin/env node
// Inspect staged blobs, including files auto-staged by the studio's commit tool.
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const git = (...args) => execFileSync('git',args,{maxBuffer:64*1024*1024});
const common = git('rev-parse','--git-common-dir').toString().trim();
const approvals = path.join(common,'studio-approved.json');
const allowed = fs.existsSync(approvals) ? JSON.parse(fs.readFileSync(approvals,'utf8')) : {};
const files = git('diff','--cached','--no-renames','--name-only','--diff-filter=ACMRT','-z')
  .toString().split('\0').filter(Boolean);
let blocked = 0;
for (const file of files) {
  const p = file.normalize('NFKC');
  const blob = git('show',':'+file);
  const sum = createHash('sha256').update(blob).digest('hex');
  const changes = git('diff','--cached','--no-ext-diff','--no-textconv','--no-renames','-U0','--',file)
    .toString().split('\n').filter(l=>l.startsWith('+') && !l.startsWith('+++ ')).map(l=>l.slice(1)).join('\n');
  const privatePath = /(^|\/)(private|unreleased|spoilers|environment\.env|private-instructions\.md|studio-approved\.json)(\/|$)/i.test(p);
  const newWork = /^(episodes\/(?!EP001\/|幕后01\/)|characters\/(?!CH00[12]\/|README\.md$))/i.test(p);
  const storyFile = /剧本|分镜|台词|结局|彩蛋|反转|配音说明|提示词|逐镜|dialogue|storyboard|screenplay|\.srt$|\.ass$/i.test(p);
  const storyText = /(?:结局|反转|台词|剧透|彩蛋|包袱|旁白|对白|凶手|真相|spoiler|ending|plot twist)\s*[：:=]|(?:EP|幕后|BTS)0*(?:[2-9]|[1-9]\d+)[\\/]|(?:镜头|场景)\s*\d+\s*[:：]|^\s*[^|\n]{1,14}[：:]\s*[「“]|^\s*\d+(?:\.\d+)?\|\d+(?:\.\d+)?\|/im.test(changes);
  const restricted = newWork || storyFile || storyText || blob.includes(0);
  if (privatePath || (restricted && !(Object.hasOwn(allowed,file) && allowed[file]===sum))) {
    console.error('公开检查拦截',JSON.stringify(file),privatePath?'私有文件':'需审阅版本 '+sum);
    blocked++;
  }
}
if (blocked) {
  console.error('请在仓库外保存未发布资料，核对 docs/publication.md。检查未修改任何文件或暂存内容。');
  process.exitCode=1;
} else console.log('公开范围检查通过，已检查 '+files.length+' 个暂存文件。');

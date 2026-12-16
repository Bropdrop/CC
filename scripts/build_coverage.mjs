// Deterministic coverage generation; no external dependencies. Node.js 18+.
import {readFileSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
function generateCoverage(inv,reg){
 const by=new Map(),ids=new Set(),paths=new Set(),links=new Map();
 for(const x of inv.sections){if(JSON.stringify(x.en.section_numbers)!==JSON.stringify(x.fr.section_numbers))throw Error("Bilingual identifier mismatch");for(const n of x.en.section_numbers){if(by.has(n))throw Error("Duplicate section identifier "+n);by.set(n,x.en.record_type);}}
 if(inv.counts.body_section_records!==inv.sections.length)throw Error("Inventory count mismatch");
 for(const e of reg.entries){if(ids.has(e.id)||paths.has(e.path))throw Error("Duplicate entry");ids.add(e.id);paths.add(e.path);for(const s of e.legal_sources){if(s.instrument_id!=="criminal_code")continue;for(const p of s.provisions)if(!s.sections.includes(p.split("(")[0]))throw Error("Undeclared provision "+p);
 for(const n of s.sections){if(by.get(n)!=="section_record")throw Error("Invalid declared section "+n);const refs=s.provisions.filter(p=>p.split("(")[0]===n);if(!refs.length)throw Error("Section missing provision reference "+n);if(!links.has(n))links.set(n,[]);links.get(n).push({id:e.id,path:e.path,title:e.title,provisions:refs});}}}
 const records=inv.sections.map(x=>{const refs=x.en.section_numbers.flatMap(n=>links.get(n)||[]);return {label:x.en.source_label,identifiers:x.en.section_numbers,heading:x.en.heading,part:x.en.heading_path[0]||"Other",record_type:x.en.record_type,status:x.en.record_type==="section_record"?(refs.length?"selected_draft":"unwritten"):x.en.record_type,entries:refs};});
 const counts={records:records.length,selected_draft:records.filter(x=>x.status==="selected_draft").length,unwritten:records.filter(x=>x.status==="unwritten").length,repealed:records.filter(x=>x.status==="repealed").length,absent:records.filter(x=>x.status==="no_sections_placeholder").length,entries:reg.entries.length};
 if(counts.selected_draft+counts.unwritten+counts.repealed+counts.absent!==counts.records)throw Error("Unrecognized coverage status");
 const groups=new Map();for(const x of records){if(!groups.has(x.part))groups.set(x.part,[]);groups.get(x.part).push(x);}
 const esc=s=>s.replaceAll("|","\\|").replaceAll("\n"," ");
 let index=`# Criminal Code: provision-by-provision index\n\nGenerated from the pinned Justice Canada inventory current to ${inv.source_current_to}, and the integrated entry register prepared ${reg.prepared_on}. The inventory is not a declaration of present legal force. Each record appears once, including grouped repeals and absent-number placeholders. A draft link means some declared scope is explained, not that the entire section has been rewritten or reviewed.\n\n**${counts.records} records indexed; ${counts.selected_draft} with selected draft references; ${counts.unwritten} without a draft reference; ${counts.repealed} repeal records; ${counts.absent} absent-number placeholder.** The ${counts.entries} reader entries include Charter explanations. Appendix containers are separately listed below and not counted as body sections. No professional legal review is claimed.\n\n[Official Code](https://laws-lois.justice.gc.ca/eng/acts/C-46/) · [Reader guide](../README.md) · [Machine-readable index](../data/provision-coverage.json)\n\n## Coverage by part\n\n| Part | Draft references | Unwritten | Repealed / absent |\n| --- | ---: | ---: | ---: |\n`+[...groups].map(([g,x])=>`| ${esc(g)} | ${x.filter(y=>y.status==="selected_draft").length} | ${x.filter(y=>y.status==="unwritten").length} | ${x.filter(y=>!["selected_draft","unwritten"].includes(y.status)).length} |`).join("\n")+"\n";
 for(const [g,x] of groups){index+=`\n## ${g}\n\n| Section | Official marginal note | Explanation / status |\n| --- | --- | --- |\n`+x.map(y=>`| ${esc(y.label)} | ${esc(y.heading||"—")} | ${y.entries.length?y.entries.map(z=>`[${esc(z.title)}](../${z.path}) (${esc(z.provisions.join(", "))})`).join("; "):y.status==="unwritten"?"Unwritten":y.status==="repealed"?"Repeal marker":"Absent-number placeholder"} |`).join("\n")+"\n";}
 index+="\n## Appendices (not rewritten)\n\nThe pinned source also contains these appendix categories. No reader coverage is claimed.\n\n"+Object.entries(inv.appendix_categories.en).map(([k,v])=>`- ${k.replaceAll("_"," ")}: ${v}`).join("\n")+"\n";
 return {index,data:{schema_version:1,source_commit:inv.generated_from_commit,source_current_to:inv.source_current_to,meaning:"Selected draft references only; not a measure of full legal coverage or force.",counts,appendix_categories:inv.appendix_categories,records}};
}
const root=new URL('../',import.meta.url);
const read=p=>JSON.parse(readFileSync(new URL(p,root),'utf8'));
const out=generateCoverage(read('data/section-inventory.json'),read('data/entries.json'));
for(const [p,s] of [['docs/provision-index.md',out.index],['data/provision-coverage.json',JSON.stringify(out.data,null,2)+'\n']]){
 const u=new URL(p,root);if(process.argv.includes('--check')){if(readFileSync(u,'utf8')!==s)throw Error('Stale generated file: '+p);}else writeFileSync(u,s,'utf8');
}
console.log(JSON.stringify(out.data.counts));
